# Account deletion

Profile > Delete Account (`Views/Profile/DeleteAccountView.swift`, `Networking/AccountDeletion.swift`). Required by App Store guideline 5.1.1(v) for any app that lets people create an account.

## What it does

1. Asks the person to confirm who they are again: their password, or a Google sign-in. Firebase refuses to delete an account that has not signed in recently, so this happens first.
2. Deletes every sighting they posted, plus the annotations they wrote on those sightings.
3. Deletes every annotation they wrote on other people's sightings (a collection-group query).
4. Deletes `users/{uid}`.
5. Deletes the Firebase Auth account, last, so a failure part-way leaves an account they can still use to try again.
6. Clears what the device kept: username, accepted terms, saved sightings, unsent uploads.

What stays, and the screen says so: other people's annotations on their sightings (theirs to remove), `feedback` documents they sent (not publicly readable; the rules do not let a client delete them), and copies already given to research partners or merged into aggregated datasets (as the Terms describe).

## One-time setup before step 3 works

Step 3 needs a rule and an index that have to be deployed:

```bash
cd /path/to/birdmap && firebase deploy --only firestore
```

This publishes `firestore.rules` (new recursive `match /{path=**}/annotations/{id}` rule) and `firestore.indexes.json` (a collection-group index on `annotations.userId`). Until then the query fails; the app carries on, deletes everything else, and the account is gone, but annotations written on other people's sightings stay. Deploy before the first real deletion, and before submitting to App Review.

## Testing

Use a throwaway account: sign up, post a sighting, annotate someone else's, delete the account, and check the console that the sighting, the annotation and `users/{uid}` are gone and that signing in again fails. A reviewer will also try this, so give them a demo account (App Review > Sign-In Information) they are free to delete, or a second one.
