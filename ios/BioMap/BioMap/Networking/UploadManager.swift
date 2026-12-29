import Foundation
import Network
import UIKit
import FirebaseAuth
import FirebaseFirestore

/// One sighting waiting to be uploaded.
struct QueuedUpload: Codable, Identifiable, Equatable {
    enum Kind: String, Codable { case photo, audio }
    enum State: String, Codable { case waiting, uploading, failed }
    struct Extra: Codable, Equatable { let species: String; let confidence: Double }
    /// An annotation the person wrote (for example the AI review) before the sighting finished uploading.
    struct Annotation: Codable, Equatable {
        /// Firestore document id, fixed when queued so a retry can't post it twice. Optional so queues saved by older builds
        /// still load.
        var id: String?
        let species: String
        let confidence: Double
        let behavior: String?
        let agePlumage: String?
        let reviewOfAI: String?
    }

    /// Also the Firestore document id of the sighting, so annotations can be attached before it exists.
    let id: String
    let kind: Kind
    let userId: String
    let fileName: String                // inside the queue folder
    let audioFilename: String?
    let latitude: Double
    let longitude: Double
    let notes: String?
    let aiSpecies: String?
    let aiConfidence: Double?
    let extras: [Extra]
    let aiAnalyzed: Bool
    let createdAt: Date
    var state: State = .waiting
    var attempts = 0
    var nextAttempt: Date?
    var lastError: String?
    var annotations: [Annotation] = []
}

/// A queue of sightings waiting to upload, so the person can keep using the app (take the next photo, browse the map)
/// while earlier ones send. The queue is saved to disk, so it survives the app being closed, and it retries on its own
/// with a growing delay, when the network comes back, when the app returns to the foreground and when you sign in.
///
/// Each sighting is created under an id chosen up front (`QueuedUpload.id`) and creation is idempotent, so a retry after
/// a half-finished attempt can never make a duplicate. Uploads run one at a time, oldest first.
@MainActor
final class UploadManager: ObservableObject {
    static let shared = UploadManager(
        directory: UploadManager.defaultDirectory,
        currentUserID: { FirebaseService.shared.currentUID },
        perform: { item, data in try await FirebaseService.shared.performQueuedUpload(item, data: data) },
        submitAnnotation: { id, a in
            try await FirebaseService.shared.submitAnnotationNow(sightingID: id, species: a.species, confidence: a.confidence,
                                                                 behavior: a.behavior, agePlumage: a.agePlumage, reviewOfAI: a.reviewOfAI,
                                                                 documentID: a.id)
        })

    static let maxAttempts = 6
    /// Connection errors retry at the delay of this attempt (20 s), however many there have been.
    static let connectivityRetryStep = 3

    @Published private(set) var items: [QueuedUpload] = []
    /// Bumped each time one finishes, so the status pill can show "Uploaded" for a moment.
    @Published private(set) var finishedCount = 0
    @Published private(set) var isOnline = true

    private let directory: URL
    private let currentUserID: () -> String?
    private let perform: (QueuedUpload, Data) async throws -> Void
    private let submitAnnotation: (String, QueuedUpload.Annotation) async throws -> Void
    private let retryDelay: (Int) -> TimeInterval
    private var running = false
    private var retryTask: Task<Void, Never>?
    private let monitor = NWPathMonitor()
    private var authHandle: AuthStateDidChangeListenerHandle?

    static var defaultDirectory: URL {
        FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0]
            .appendingPathComponent("UploadQueue", isDirectory: true)
    }

    init(directory: URL,
         currentUserID: @escaping () -> String?,
         perform: @escaping (QueuedUpload, Data) async throws -> Void,
         submitAnnotation: @escaping (String, QueuedUpload.Annotation) async throws -> Void,
         retryDelay: @escaping (Int) -> TimeInterval = { min(300, 5 * pow(2, Double($0 - 1))) },
         watchNetworkAndAuth: Bool = true) {
        self.directory = directory
        self.currentUserID = currentUserID
        self.perform = perform
        self.submitAnnotation = submitAnnotation
        self.retryDelay = retryDelay
        try? FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
        load()
        guard watchNetworkAndAuth else { return }
        monitor.pathUpdateHandler = { [weak self] path in
            Task { @MainActor in self?.setOnline(path.status == .satisfied) }
        }
        monitor.start(queue: DispatchQueue(label: "biomap.uploadmonitor"))
        authHandle = Auth.auth().addStateDidChangeListener { [weak self] _, _ in Task { @MainActor in self?.resume() } }
    }

    deinit { monitor.cancel(); if let authHandle { Auth.auth().removeStateDidChangeListener(authHandle) } }

    // MARK: - What the UI shows

    /// The signed-in person's items (others stay saved until they sign back in).
    var mine: [QueuedUpload] {
        guard let uid = currentUserID() else { return [] }
        return items.filter { $0.userId == uid }
    }
    var failedCount: Int { mine.filter { $0.state == .failed }.count }
    var activeCount: Int { mine.filter { $0.state != .failed }.count }
    func fileURL(for item: QueuedUpload) -> URL { directory.appendingPathComponent(item.fileName) }

    // MARK: - Adding

    /// Saves the sighting's media to disk and queues it. Returns the sighting id, or nil if it could not be saved.
    @discardableResult
    func enqueue(kind: QueuedUpload.Kind, data: Data, audioFilename: String? = nil, latitude: Double, longitude: Double,
                 notes: String?, aiSpecies: String?, aiConfidence: Double?, extras: [QueuedUpload.Extra], aiAnalyzed: Bool,
                 id: String = UUID().uuidString) -> String? {
        guard let uid = currentUserID() else { return nil }
        let fileName = id + (kind == .photo ? ".jpg" : ".m4a")
        do { try data.write(to: directory.appendingPathComponent(fileName), options: .atomic) } catch { return nil }
        items.append(QueuedUpload(id: id, kind: kind, userId: uid, fileName: fileName, audioFilename: audioFilename,
                                  latitude: latitude, longitude: longitude, notes: notes, aiSpecies: aiSpecies,
                                  aiConfidence: aiConfidence, extras: extras, aiAnalyzed: aiAnalyzed, createdAt: Date()))
        save()
        resume()
        return id
    }

    /// If the sighting is still queued, keeps the annotation with it and sends it once the sighting exists. Returns false
    /// when the sighting is already uploaded (or was never queued), meaning the caller should send it straight away.
    func deferAnnotation(sightingID: String, _ annotation: QueuedUpload.Annotation) -> Bool {
        guard let i = items.firstIndex(where: { $0.id == sightingID }) else { return false }
        var annotation = annotation
        if annotation.id == nil { annotation.id = UUID().uuidString }
        items[i].annotations.append(annotation)
        save()
        return true
    }

    // MARK: - Controls

    func retry(_ id: String) {
        guard let i = items.firstIndex(where: { $0.id == id }) else { return }
        items[i].state = .waiting; items[i].attempts = 0; items[i].nextAttempt = nil; items[i].lastError = nil
        save(); resume()
    }

    func remove(_ id: String) {
        guard let i = items.firstIndex(where: { $0.id == id }), items[i].state != .uploading else { return }
        try? FileManager.default.removeItem(at: fileURL(for: items[i]))
        items.remove(at: i)
        save()
    }

    /// Before an account is deleted: drop everything it still has waiting, then wait (up to `timeout`) for an upload
    /// already in flight to finish, so nothing is created after its sightings have been deleted.
    func clearForAccountDeletion(uid: String, timeout: TimeInterval = 60) async {
        for item in items where item.userId == uid && item.state != .uploading {
            try? FileManager.default.removeItem(at: fileURL(for: item))
        }
        items.removeAll { $0.userId == uid && $0.state != .uploading }
        save()
        let deadline = Date().addingTimeInterval(timeout)
        while items.contains(where: { $0.userId == uid && $0.state == .uploading }), Date() < deadline {
            try? await Task.sleep(nanoseconds: 250_000_000)
        }
    }

    /// Drops everything for one account (used when it is deleted).
    func removeAll(forUser uid: String) {
        for item in items where item.userId == uid { try? FileManager.default.removeItem(at: fileURL(for: item)) }
        items.removeAll { $0.userId == uid }
        save()
    }

    // MARK: - Running

    /// Called by the network monitor. Coming back online sends everything at once, without waiting out retry delays.
    func setOnline(_ online: Bool) {
        let was = isOnline
        isOnline = online
        guard online, !was else { return }
        for i in items.indices where items[i].state == .waiting { items[i].nextAttempt = nil }
        save()
        resume()
    }

    /// Runs the queue and returns once it has nothing more it can send right now (used by the background task).
    func drain() async {
        resume()
        while running, !Task.isCancelled { try? await Task.sleep(nanoseconds: 500_000_000) }
    }

    /// Errors that mean "no usable connection".
    static func isConnectivity(_ error: Error) -> Bool {
        let ns = error as NSError
        if ns.domain == NSURLErrorDomain { return true }
        if ns.domain == FirestoreErrorDomain {
            return [FirestoreErrorCode.unavailable, .deadlineExceeded].map(\.rawValue).contains(ns.code)
        }
        return false
    }

    /// Starts (or continues) uploading whatever is due. Safe to call at any time.
    func resume() {
        guard !running else { return }
        running = true
        Task { await run() }
    }

    /// The background time iOS grants for one run. Ending it is idempotent: the expiry handler and the end of the run
    /// can both call `end()` without ending the same task twice.
    private final class BackgroundWindow {
        var id = UIBackgroundTaskIdentifier.invalid
        var expired = false
        func end() {
            guard id != .invalid else { return }
            UIApplication.shared.endBackgroundTask(id)
            id = .invalid
        }
    }

    private func run() async {
        let window = BackgroundWindow()
        window.id = UIApplication.shared.beginBackgroundTask(withName: "biomap.upload") {
            // Time is up. Only release the background task here: the loop is still suspended mid-upload and finishes,
            // and clears `running`, itself when the app runs again.
            window.expired = true
            window.end()
        }
        defer {
            running = false
            window.end()
            scheduleRetry()
        }
        // With no signal nothing is attempted: items just wait, and the network monitor starts them again.
        while isOnline, let i = nextDueIndex() {
            // Out of background time: don't start another upload that would be frozen half-way; the next foreground resumes.
            if window.expired && UIApplication.shared.applicationState == .background { break }
            items[i].state = .uploading
            let item = items[i]
            save()
            do {
                let data = try Data(contentsOf: fileURL(for: item))
                try await perform(item, data)
                // Annotations written before (or while) this uploaded. Each is removed only once it has been sent, so a
                // failure keeps it for the retry; on that retry `perform` sees the sighting already exists and returns.
                while let a = items.first(where: { $0.id == item.id })?.annotations.first {
                    try await submitAnnotation(item.id, a)
                    if let j = items.firstIndex(where: { $0.id == item.id }), items[j].annotations.first == a {
                        items[j].annotations.removeFirst()
                    }
                    save()
                }
                if let j = items.firstIndex(where: { $0.id == item.id }) {
                    try? FileManager.default.removeItem(at: fileURL(for: items[j]))
                    items.remove(at: j)
                }
                finishedCount += 1
                save()
            } catch {
                guard let j = items.firstIndex(where: { $0.id == item.id }) else { continue }
                items[j].lastError = error.localizedDescription
                // A weak or missing signal is not the sighting's fault: it never counts towards giving up.
                if Self.isConnectivity(error) {
                    items[j].state = .waiting
                    items[j].nextAttempt = Date().addingTimeInterval(retryDelay(Self.connectivityRetryStep))
                    save()
                    continue
                }
                items[j].attempts += 1
                if Self.isPermanent(error) || items[j].attempts >= Self.maxAttempts {
                    items[j].state = .failed
                } else {
                    items[j].state = .waiting
                    items[j].nextAttempt = Date().addingTimeInterval(retryDelay(items[j].attempts))
                }
                save()
            }
        }
    }

    /// The oldest waiting item that belongs to the signed-in person and is due.
    private func nextDueIndex() -> Int? {
        guard let uid = currentUserID() else { return nil }
        let now = Date()
        return items.indices
            .filter { items[$0].userId == uid && items[$0].state == .waiting && (items[$0].nextAttempt ?? .distantPast) <= now }
            .min { items[$0].createdAt < items[$1].createdAt }
    }

    private func scheduleRetry() {
        retryTask?.cancel()
        guard let uid = currentUserID(),
              let next = items.filter({ $0.userId == uid && $0.state == .waiting }).compactMap(\.nextAttempt).min() else { return }
        let wait = max(0.05, next.timeIntervalSinceNow)
        retryTask = Task { [weak self] in
            try? await Task.sleep(nanoseconds: UInt64(wait * 1_000_000_000))
            guard !Task.isCancelled else { return }
            self?.resume()
        }
    }

    /// Errors that retrying cannot fix (a bad file, or the rules refusing the write).
    static func isPermanent(_ error: Error) -> Bool {
        if let app = error as? AppError, app == .invalidImage { return true }
        let ns = error as NSError
        if ns.domain == FirestoreErrorDomain {
            return [FirestoreErrorCode.permissionDenied, .invalidArgument, .unauthenticated].map(\.rawValue).contains(ns.code)
        }
        return false
    }

    // MARK: - Saved state

    private var stateFile: URL { directory.appendingPathComponent("queue.json") }

    private func save() {
        let encoder = JSONEncoder(); encoder.dateEncodingStrategy = .iso8601
        if let data = try? encoder.encode(items) { try? data.write(to: stateFile, options: .atomic) }
    }

    private func load() {
        let decoder = JSONDecoder(); decoder.dateDecodingStrategy = .iso8601
        guard let data = try? Data(contentsOf: stateFile), var saved = try? decoder.decode([QueuedUpload].self, from: data) else { return }
        // Anything that was mid-upload when the app closed starts again; creation is idempotent.
        for i in saved.indices where saved[i].state == .uploading { saved[i].state = .waiting }
        items = saved
    }
}

extension AppError: Equatable {}

extension FirebaseService {
    /// Uploads one queued sighting: the media, then the sighting document under the queued id. Creating it is a no-op if
    /// an earlier attempt already got that far.
    func performQueuedUpload(_ item: QueuedUpload, data: Data) async throws {
        guard currentUID == item.userId else { throw AppError.notLoggedIn }
        let existing = try? await db.collection("sightings").document(item.id).getDocument()
        if existing?.exists == true { return }
        let extras = item.extras.map { BirdCandidate(species: $0.species, confidence: $0.confidence) }
        switch item.kind {
        case .photo:
            var species = item.aiSpecies, confidence = item.aiConfidence
            // Submitted in a hurry, before on-device identification finished: run it now.
            if species == nil, !item.aiAnalyzed, let image = UIImage(data: data),
               let top = await BirdClassifier.shared.classifyTopN(image: image, count: 1).first {
                species = top.species
                confidence = Double(top.confidence)
            }
            let (photoURL, thumb) = try await uploadImage(data, sightingID: item.id)
            _ = try await createSighting(id: item.id, photoURL: photoURL, thumbnailURL: thumb, audioURL: nil, mediaType: "photo",
                                         latitude: item.latitude, longitude: item.longitude, notes: item.notes,
                                         aiSpecies: species, aiConfidence: confidence, aiAdditionalSpecies: extras,
                                         observedAt: item.createdAt)
        case .audio:
            let audioURL = try await uploadAudio(data, sightingID: item.id, filename: item.audioFilename ?? "recording.m4a")
            _ = try await createSighting(id: item.id, photoURL: nil, thumbnailURL: nil, audioURL: audioURL, mediaType: "audio",
                                         latitude: item.latitude, longitude: item.longitude, notes: item.notes,
                                         aiSpecies: item.aiSpecies, aiConfidence: item.aiConfidence,
                                         aiAdditionalSpecies: extras, aiAnalyzed: item.aiAnalyzed, observedAt: item.createdAt)
        }
    }
}
