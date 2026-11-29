import SwiftUI

/// What is being reported: a whole sighting, or one annotation on it.
struct ReportTarget: Identifiable {
    let sightingID: String
    var annotationID: String?
    let userID: String
    let username: String?
    var id: String { sightingID + "/" + (annotationID ?? "") }
    var noun: String { annotationID == nil ? "sighting" : "annotation" }
}

/// Report a sighting or annotation. Asks why, optionally adds detail, and can also hide that person's content on this
/// device straight away.
struct ReportSheet: View {
    @Environment(\.colorScheme) private var scheme
    @Environment(\.dismiss) private var dismiss
    let target: ReportTarget

    @State private var reason: ReportReason?
    @State private var details = ""
    @State private var hideUser = true
    @State private var sending = false
    @State private var sent = false
    @State private var error: String?

    var body: some View {
        let c = ThemeColors(scheme: scheme)
        NavigationStack {
            if sent {
                VStack(spacing: 14) {
                    Image(systemName: "checkmark.circle.fill").font(.system(size: 48)).foregroundStyle(c.accent)
                    Text("Thanks. We'll review it.").font(Theme.sansSemibold(18)).foregroundStyle(c.fg)
                    Text(hideUser ? "You won't see \(target.username ?? "this user")'s content on this device any more." : "We review every report.")
                        .font(Theme.sans(14)).foregroundStyle(c.fgSoft).multilineTextAlignment(.center)
                    Button("Done") { dismiss() }.font(Theme.sansSemibold(16)).foregroundStyle(c.accent).padding(.top, 8)
                }
                .padding(32)
                .frame(maxHeight: .infinity)
                .background(c.bg)
            } else {
                Form {
                    Section {
                        ForEach(ReportReason.allCases) { r in
                            Button { reason = r } label: {
                                HStack {
                                    Text(r.title).foregroundStyle(c.fg)
                                    Spacer()
                                    if reason == r { Image(systemName: "checkmark").foregroundStyle(c.accent) }
                                }
                            }
                            .listRowBackground(c.bg)
                            .accessibilityAddTraits(reason == r ? .isSelected : [])
                        }
                    } header: { Text("Why are you reporting this \(target.noun)?") }

                    Section {
                        TextField("Anything we should know? (optional)", text: $details, axis: .vertical)
                            .lineLimit(3...6).listRowBackground(c.bg)
                    }

                    Section {
                        Toggle("Hide \(target.username ?? "this user")'s content on this device", isOn: $hideUser)
                            .listRowBackground(c.bg)
                    } footer: { Text("They aren't told. You can undo this in Profile, under Blocked users.") }

                    if let error {
                        Section { Text(error).font(Theme.sans(13)).foregroundStyle(.red).listRowBackground(c.bg) }
                    }

                    Section {
                        Button {
                            Task { await send() }
                        } label: {
                            HStack { if sending { ProgressView() }; Text("Send report").font(Theme.sansSemibold(16)) }
                                .frame(maxWidth: .infinity)
                        }
                        .disabled(reason == nil || sending)
                        .listRowBackground(c.bg)
                    }
                }
                .scrollContentBackground(.hidden)
                .background(c.bg)
                .navigationTitle("Report \(target.noun)")
                .navigationBarTitleDisplayMode(.inline)
                .toolbar { ToolbarItem(placement: .cancellationAction) { Button("Cancel") { dismiss() } } }
            }
        }
    }

    private func send() async {
        guard let reason else { return }
        sending = true; error = nil
        defer { sending = false }
        do {
            try await FirebaseService.shared.submitReport(
                sightingID: target.sightingID, annotationID: target.annotationID, targetUserID: target.userID,
                targetUsername: target.username, reason: reason, details: details)
            if hideUser { BlockedUsers.shared.block(target.userID, name: target.username) }
            sent = true
        } catch {
            self.error = "Couldn't send the report: \(error.localizedDescription)"
        }
    }
}

/// Profile > Blocked users: who this device hides, with a way to undo it.
struct BlockedUsersView: View {
    @Environment(\.colorScheme) private var scheme
    @ObservedObject private var blocked = BlockedUsers.shared

    var body: some View {
        let c = ThemeColors(scheme: scheme)
        List {
            if blocked.users.isEmpty {
                Text("You haven't hidden anyone.").font(Theme.sans(14)).foregroundStyle(c.fgSoft).listRowBackground(c.bg)
            } else {
                ForEach(blocked.users.sorted(by: { $0.value < $1.value }), id: \.key) { id, name in
                    HStack {
                        Text(name).foregroundStyle(c.fg)
                        Spacer()
                        Button("Unhide") { blocked.unblock(id) }.foregroundStyle(c.accent)
                    }
                    .listRowBackground(c.bg)
                }
            }
        }
        .scrollContentBackground(.hidden)
        .background(c.bg)
        .navigationTitle("Blocked users")
        .navigationBarTitleDisplayMode(.inline)
    }
}
