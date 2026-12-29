import SwiftUI
import AVFoundation
import CoreLocation
#if canImport(UIKit)
import UIKit
#endif

@MainActor
final class CameraViewModel: NSObject, ObservableObject, CLLocationManagerDelegate {
    @Published var capturedImage: UIImage?
    /// Top classification result — used for the upload payload and the primary badge.
    @Published var aiSuggestion: ClassificationResult?
    /// Top-3 on-device results shown as alternatives in the UI.
    @Published var aiCandidates: [ClassificationResult] = []
    /// Additional distinct species found via saliency-region detection
    /// (MultiBirdDetector) — birds in the same frame beyond aiSuggestion.
    @Published var aiAdditionalSuggestions: [BirdCandidate] = []
    /// True once on-device classification has actually finished running for
    /// the current photo (regardless of outcome) — lets the UI distinguish
    /// "still classifying" from "classified, but not confident it's a bird"
    /// instead of both looking like silence.
    @Published var didClassify = false
    @Published var notes = ""
    @Published var error: String?
    /// Snapshot of the sighting + AI suggestion taken right before upload() clears
    /// state, so the post-upload AI review card has something to show.
    @Published var lastUploadedSightingID: String?
    @Published var lastAISuggestion: ClassificationResult?
    @Published var lastAdditionalSuggestions: [BirdCandidate] = []

    private let locationManager = CLLocationManager()
    private(set) var lastLocation: CLLocation?

    override init() {
        super.init()
        locationManager.delegate = self
        // Hundred-metre accuracy is sufficient for a bird sighting pin on a map
        // and uses far less GPS power than the default kCLLocationAccuracyBest.
        locationManager.desiredAccuracy = kCLLocationAccuracyHundredMeters
        locationManager.distanceFilter = 50 // only update after moving 50m — suppresses noise
        locationManager.requestWhenInUseAuthorization()
    }

    /// Call when the camera/report tab becomes active.
    func startLocationUpdates() {
        locationManager.startUpdatingLocation()
    }

    /// Call when the camera/report tab goes inactive to stop GPS hardware.
    func stopLocationUpdates() {
        locationManager.stopUpdatingLocation()
    }

    func setLastLocation(_ location: CLLocation) {
        lastLocation = location
    }

    func setImage(_ image: UIImage) {
        capturedImage = image
        aiSuggestion = nil
        aiCandidates = []
        aiAdditionalSuggestions = []
        didClassify = false
        // The previous submission's review card gives way to the new photo.
        lastUploadedSightingID = nil
        lastAISuggestion = nil
        lastAdditionalSuggestions = []
        Task {
            let results = await BirdClassifier.shared.classifyTopN(image: image, count: 3)
            // In rapid succession the person may have submitted or replaced this photo while it was being looked at.
            guard capturedImage === image else { return }
            aiCandidates = results
            aiSuggestion = results.first
            var extras = await MultiBirdDetector.detectAdditional(in: image, primarySpecies: results.first?.species)
            guard capturedImage === image else { return }
            // The whole frame often gives no answer when two birds share it; promote the best window answer instead.
            if results.isEmpty, let best = extras.first {
                let promoted = ClassificationResult(species: best.species, confidence: Float(best.confidence))
                aiCandidates = [promoted]
                aiSuggestion = promoted
                extras.removeFirst()
            }
            aiAdditionalSuggestions = extras
            didClassify = true
        }
    }

    /// Discards the current photo and its AI results so a new one can be taken.
    func retake() {
        capturedImage = nil
        aiSuggestion = nil
        aiCandidates = []
        aiAdditionalSuggestions = []
        didClassify = false
        notes = ""
        error = nil
    }

    /// Queues the sighting and returns at once, so the next photo can be taken while this one uploads
    /// (see UploadManager, which keeps it across app launches and retries on its own).
    func upload() async {
        guard let image = capturedImage,
              let data = image.jpegData(compressionQuality: 0.85) else {
            error = "No photo selected"
            return
        }
        // Use last known location, or fall back to a default if GPS hasn't fixed yet
        // (simulator never gets GPS — real device will have a proper fix)
        let location = lastLocation ?? CLLocation(latitude: 37.7749, longitude: -122.4194)
        error = nil
        guard let sightingID = UploadManager.shared.enqueue(
            kind: .photo, data: data,
            latitude: location.coordinate.latitude, longitude: location.coordinate.longitude,
            notes: notes.isEmpty ? nil : notes,
            aiSpecies: aiSuggestion?.species, aiConfidence: aiSuggestion.map { Double($0.confidence) },
            extras: aiAdditionalSuggestions.map { .init(species: $0.species, confidence: $0.confidence) },
            aiAnalyzed: didClassify        // false: submitted before identification finished, so the queue runs it
        ) else {
            error = "Couldn't save this sighting to send. Check that you're signed in and that your phone has free space."
            return
        }
        lastUploadedSightingID = sightingID
        lastAISuggestion = aiSuggestion
        lastAdditionalSuggestions = aiAdditionalSuggestions
        uploadSuccess = true
        capturedImage = nil
        aiSuggestion = nil
        aiCandidates = []
        aiAdditionalSuggestions = []
        didClassify = false
        notes = ""
    }


    // CLLocationManagerDelegate
    nonisolated func locationManager(_ manager: CLLocationManager, didUpdateLocations locations: [CLLocation]) {
        guard let location = locations.last else { return }
        Task { @MainActor in self.setLastLocation(location) }
    }
}
