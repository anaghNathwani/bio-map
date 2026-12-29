import Foundation
import FirebaseAuth
import FirebaseFirestore
import GoogleSignIn

/// In-app account deletion (App Store guideline 5.1.1(v)): removes the account, the sightings it posted, the annotations
/// it wrote, and the data kept on this device.
///
/// Order matters. Firebase only allows deleting an account shortly after signing in, so the caller re-authenticates
/// first. The Firestore data goes next, because the rules need a signed-in owner and would refuse once the account is
/// gone, and the auth account is deleted last, so a failure part-way leaves a usable account to try again with.
extension FirebaseService {
    enum SignInMethod { case password, google, other }

    var signInMethod: SignInMethod {
        let ids = Auth.auth().currentUser?.providerData.map(\.providerID) ?? []
        if ids.contains("password") { return .password }
        if ids.contains("google.com") { return .google }
        return .other
    }

    var currentEmail: String? { Auth.auth().currentUser?.email }

    func reauthenticate(password: String) async throws {
        guard let user = Auth.auth().currentUser, let email = user.email else { throw AppError.notLoggedIn }
        try await user.reauthenticate(with: EmailAuthProvider.credential(withEmail: email, password: password))
    }

    func reauthenticateWithGoogle() async throws {
        guard let user = Auth.auth().currentUser,
              let rootVC = await UIApplication.shared.connectedScenes
                .compactMap({ $0 as? UIWindowScene }).first?.windows.first?.rootViewController
        else { throw AppError.notLoggedIn }
        let result = try await GIDSignIn.sharedInstance.signIn(withPresenting: rootVC)
        guard let idToken = result.user.idToken?.tokenString else { throw AppError.notLoggedIn }
        try await user.reauthenticate(with: GoogleAuthProvider.credential(
            withIDToken: idToken, accessToken: result.user.accessToken.tokenString))
    }

    /// Deletes everything. Throws if the sightings or account could not be removed. Returns false when the annotations the
    /// account wrote on other people's sightings could not be removed (the collection-group rule and index in
    /// firestore.rules / docs/ACCOUNT_DELETION.md are not deployed), in which case everything else is still deleted.
    @discardableResult
    func deleteAccount(progress: @escaping @MainActor (String) -> Void) async throws -> Bool {
        guard let user = Auth.auth().currentUser else { throw AppError.notLoggedIn }
        let uid = user.uid

        // Nothing may upload once deletion starts, or it would outlive the account.
        await progress("Stopping uploads…")
        await UploadManager.shared.clearForAccountDeletion(uid: uid)

        await progress("Deleting your sightings…")
        let sightings = try await db.collection("sightings").whereField("userId", isEqualTo: uid).getDocuments()
        for sighting in sightings.documents {
            // Annotations on your own sightings that you wrote yourself (others' annotations are theirs to remove).
            let own = try await sighting.reference.collection("annotations").whereField("userId", isEqualTo: uid).getDocuments()
            try await deleteAll(own.documents.map(\.reference))
        }
        try await deleteAll(sightings.documents.map(\.reference))

        await progress("Deleting your annotations…")
        var annotationsRemoved = true
        do {
            let annotations = try await db.collectionGroup("annotations").whereField("userId", isEqualTo: uid).getDocuments()
            try await deleteAll(annotations.documents.map(\.reference))
        } catch {
            // Usually the collection-group rule or index isn't deployed. The account is still deleted, so tell the
            // operator (feedback is emailed to them) which account's annotations need removing by hand.
            annotationsRemoved = false
            try? await submitFeedback(
                kind: .other,
                message: "Account deletion: the annotations this account (\(uid)) wrote on other people's sightings could not be removed automatically (\(error.localizedDescription)). Remove them with the Admin SDK, then deploy firestore.rules and firestore.indexes.json.",
                username: await fetchUsername(), email: nil)
        }

        await progress("Deleting your profile…")
        try await db.collection("users").document(uid).delete()

        await progress("Closing your account…")
        try await user.delete()

        Self.wipeLocalData(uid: uid)
        return annotationsRemoved
    }

    private func deleteAll(_ refs: [DocumentReference]) async throws {
        for chunk in stride(from: 0, to: refs.count, by: 400).map({ Array(refs[$0..<min($0 + 400, refs.count)]) }) {
            let batch = db.batch()
            chunk.forEach { batch.deleteDocument($0) }
            try await batch.commit()
        }
    }

    /// What this device kept about the account: name, accepted terms, saved sightings, unsent uploads, hidden users.
    static func wipeLocalData(uid: String) {
        let defaults = UserDefaults.standard
        for key in ["username", "termsAccepted.\(uid)", "saved_sighting_ids", "pending_uploads"] { defaults.removeObject(forKey: key) }
        Task { @MainActor in
            UploadManager.shared.removeAll(forUser: uid)
            BlockedUsers.shared.removeAll()      // whom this person hid is theirs, not the next account's on this phone
        }
        let caches = FileManager.default.urls(for: .cachesDirectory, in: .userDomainMask)[0]
        try? FileManager.default.removeItem(at: caches.appendingPathComponent("pending_uploads", isDirectory: true))
    }
}
