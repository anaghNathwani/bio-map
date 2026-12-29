import Foundation
import FirebaseFirestore

/// Why someone is reporting a sighting or annotation. `id` is what is stored (and what firestore.rules allows).
enum ReportReason: String, CaseIterable, Identifiable {
    case spam, harassment, inappropriate, falseReport = "false_report", privacy, other
    var id: String { rawValue }
    var title: String {
        switch self {
        case .spam: return "Spam or advertising"
        case .harassment: return "Harassment, hate or threats"
        case .inappropriate: return "Sexual, violent or otherwise inappropriate"
        case .falseReport: return "False or misleading report"
        case .privacy: return "Shows a person, or a sensitive location"
        case .other: return "Something else"
        }
    }
}

/// People whose content this device hides. Local to the device on purpose: it works at once, needs no server, and the
/// other person is never told. (A report is what asks us to act for everyone.)
@MainActor
final class BlockedUsers: ObservableObject {
    static let shared = BlockedUsers()
    private static let key = "blocked_users"       // [userId: username]

    @Published private(set) var users: [String: String]

    private init() {
        users = (UserDefaults.standard.dictionary(forKey: Self.key) as? [String: String]) ?? [:]
    }

    func isBlocked(_ userId: String) -> Bool { users[userId] != nil }

    func block(_ userId: String, name: String?) {
        users[userId] = name ?? "User"
        UserDefaults.standard.set(users, forKey: Self.key)
    }

    func unblock(_ userId: String) {
        users[userId] = nil
        UserDefaults.standard.set(users, forKey: Self.key)
    }

    func removeAll() {
        users = [:]
        UserDefaults.standard.removeObject(forKey: Self.key)
    }

    /// Non-isolated read for use inside fetch code.
    nonisolated static func blockedIDs() -> Set<String> {
        Set(((UserDefaults.standard.dictionary(forKey: key) as? [String: String]) ?? [:]).keys)
    }
}

extension FirebaseService {
    /// Files a report for review. Reports are write-only for clients (see firestore.rules); they are emailed to the
    /// operator by ml_pipeline/notify_waitlist_signups.py and can be read in the Firebase console under `reports`.
    func submitReport(sightingID: String, annotationID: String?, targetUserID: String, targetUsername: String?,
                      reason: ReportReason, details: String?) async throws {
        guard let uid = currentUID else { throw AppError.notLoggedIn }
        let info = Bundle.main.infoDictionary
        var data: [String: Any] = [
            "reporterId": uid,
            "targetType": annotationID == nil ? "sighting" : "annotation",
            "sightingId": sightingID,
            "targetUserId": targetUserID,
            "reason": reason.rawValue,
            "appVersion": "\(info?["CFBundleShortVersionString"] as? String ?? "") (\(info?["CFBundleVersion"] as? String ?? ""))",
            "notified": false,
            "createdAt": FieldValue.serverTimestamp(),
        ]
        if let name = await fetchUsername() { data["reporterName"] = name }
        if let annotationID { data["annotationId"] = annotationID }
        if let targetUsername { data["targetUsername"] = targetUsername }
        if let details, !details.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { data["details"] = String(details.prefix(1000)) }
        try await db.collection("reports").addDocument(data: data)
    }
}
