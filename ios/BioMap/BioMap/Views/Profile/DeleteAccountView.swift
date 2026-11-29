import SwiftUI

/// Profile > Delete Account. Explains what is removed, asks the person to confirm who they are again (Firebase requires a
/// recent sign-in to delete an account), then deletes everything.
struct DeleteAccountView: View {
    @EnvironmentObject private var env: AppEnvironment
    @Environment(\.colorScheme) private var scheme
    @Environment(\.dismiss) private var dismiss

    @State private var password = ""
    @State private var working = false
    @State private var step = ""
    @State private var error: String?
    @State private var confirming = false

    private var method: FirebaseService.SignInMethod { FirebaseService.shared.signInMethod }

    var body: some View {
        let c = ThemeColors(scheme: scheme)
        NavigationStack {
            Form {
                Section {
                    Text("This permanently deletes your BioMap account. It can't be undone.")
                        .font(Theme.sansSemibold(15)).foregroundStyle(c.fg)
                        .listRowBackground(c.bg)
                }
                Section {
                    bullet("Your account and profile, including your username and email.", c)
                    bullet("Every sighting you posted, with its photo or recording and location.", c)
                    bullet("Every annotation and species vote you wrote.", c)
                    bullet("What this device kept: saved sightings and any uploads waiting to send.", c)
                } header: { Text("What is deleted") }

                Section {
                    bullet("Other people's annotations on your sightings. They belong to their authors.", c)
                    bullet("Feedback and bug reports you sent us, which contain no photos and are not shown publicly.", c)
                    bullet("Copies already given to research partners or merged into aggregated datasets, as the Terms of Service describe.", c)
                } header: { Text("What may remain") }

                Section {
                    switch method {
                    case .password:
                        SecureField("Password", text: $password)
                            .textContentType(.password)
                            .listRowBackground(c.bg)
                    case .google:
                        Text("You'll be asked to sign in with Google to confirm.")
                            .font(Theme.sans(14)).foregroundStyle(c.fgSoft)
                            .listRowBackground(c.bg)
                    case .other:
                        Text("Sign out and back in, then try again.")
                            .font(Theme.sans(14)).foregroundStyle(c.fgSoft)
                            .listRowBackground(c.bg)
                    }
                } header: { Text("Confirm it's you") }

                if let error {
                    Section { Text(error).font(Theme.sans(13)).foregroundStyle(.red).listRowBackground(c.bg) }
                }

                Section {
                    Button(role: .destructive) { confirming = true } label: {
                        HStack {
                            if working { ProgressView(); Text(step).font(Theme.sans(14)) }
                            else { Text("Delete my account").font(Theme.sansSemibold(16)) }
                        }
                        .frame(maxWidth: .infinity)
                    }
                    .disabled(working || method == .other || (method == .password && password.isEmpty))
                    .listRowBackground(c.bg)
                }
            }
            .scrollContentBackground(.hidden)
            .background(c.bg)
            .navigationTitle("Delete Account")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar { ToolbarItem(placement: .cancellationAction) { Button("Cancel") { dismiss() }.disabled(working) } }
            .interactiveDismissDisabled(working)
            .confirmationDialog("Delete your account for good?", isPresented: $confirming, titleVisibility: .visible) {
                Button("Delete everything", role: .destructive) { Task { await delete() } }
                Button("Keep my account", role: .cancel) {}
            } message: {
                Text("Your sightings and annotations will be removed. This can't be undone.")
            }
        }
    }

    private func bullet(_ text: String, _ c: ThemeColors) -> some View {
        HStack(alignment: .firstTextBaseline, spacing: 8) {
            Text("•")
            Text(text)
        }
        .font(Theme.sans(14)).foregroundStyle(c.fg)
        .listRowBackground(c.bg)
    }

    private func delete() async {
        working = true; error = nil
        defer { working = false }
        do {
            step = "Confirming it's you…"
            switch method {
            case .password: try await FirebaseService.shared.reauthenticate(password: password)
            case .google: try await FirebaseService.shared.reauthenticateWithGoogle()
            case .other: return
            }
            try await FirebaseService.shared.deleteAccount { step = $0 }
            // The sign-in listener sees the account is gone and the app returns to the sign-in screen.
            env.username = nil
        } catch {
            self.error = "Couldn't delete the account: \(error.localizedDescription). Nothing more has been removed than what the message above says; you can try again."
        }
    }
}
