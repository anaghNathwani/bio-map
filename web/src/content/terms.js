// BioMap Terms of Service: the single source of truth.
// The website page (pages/TermsPage.jsx) renders this directly, and `npm run terms:swift` regenerates the iOS copy
// (ios/BioMap/BioMap/Views/Onboarding/TermsText.swift) that the onboarding screen shows. Edit here, never there.
//
// A body item is a string (a paragraph) or an array of strings (a bulleted list).
// Bump TERMS_VERSION whenever the terms change in a way users must re-accept: the app asks everyone whose accepted
// version differs, and records the version and time of each acceptance.
//
// Decisions the operator must confirm (they are legal choices, not facts about the code), marked CONFIRM:
//   - the governing-law clause (section 19) names California,
//   - the minimum age (section 2) is 13,
//   - the operator is described without a legal name (section 1): add one if BioMap becomes an entity.
// This text is a carefully drafted starting point, not legal advice. Have a lawyer review it before relying on it.

export const TERMS_VERSION = '2026-11-22'
export const TERMS_UPDATED = 'November 22, 2026'

export const TERMS_INTRO =
  'These Terms of Service (the "Terms") form a binding agreement between you and BioMap. Please read them carefully. ' +
  'By creating an account, or by tapping "I agree" in the app, you accept these Terms. If you do not agree, do not use BioMap.'

export const TERMS_SECTIONS = [
  {
    title: '1. Who we are and what these Terms cover',
    body: [
      'BioMap is a citizen-science application for recording, identifying and mapping bird sightings, available as an iOS app and a website (together, the "Service"). In these Terms, "BioMap", "we", "us" and "our" mean the independent project that operates the Service, acting through its developer.',
      'These Terms govern your access to and use of the Service, including accounts, sightings, photographs, recordings, annotations, profiles, following, messages and notifications (together, "Features"). They incorporate our Privacy Policy by reference.',
    ],
  },
  {
    title: '2. Eligibility',
    body: [
      'You must be at least 13 years old to create an account. If you are under the age of majority where you live (18 in most places), you may use the Service only with the permission of a parent or legal guardian, who agrees to these Terms on your behalf and is responsible for your use.',
      'You represent that you have the legal capacity to enter into these Terms, that you are not barred from using the Service under any applicable law, and that the information you give us is accurate.',
    ],
  },
  {
    title: '3. The Service is a beta',
    body: [
      'BioMap is pre-release software offered through Apple\'s TestFlight and the web. It may contain errors, change, be interrupted, lose data, or be withdrawn at any time, with or without notice. You use it at your own discretion and risk. We have no obligation to provide support, maintenance, updates or any particular availability.',
    ],
  },
  {
    title: '4. Your account',
    body: [
      'You are responsible for the activity on your account and for keeping your sign-in credentials confidential. Notify us promptly of any unauthorized use. You may not share your account, transfer it, or create an account for anyone else without their authorization, and you may not create an account after we have suspended or removed one of yours, unless we agree in writing.',
      'Your username is visible to other users. You may not choose a username that is unlawful, impersonates another person or organization, infringes anyone\'s rights, or is offensive.',
    ],
  },
  {
    title: '5. Your content and the license you grant us',
    body: [
      '"Your Content" means everything you submit to or through the Service, including photographs, audio recordings, locations, notes, species identifications, annotations, votes, your profile (username, biography, picture) and messages.',
      'Ownership. As between you and BioMap, you keep all ownership rights in Your Content. Nothing in these Terms transfers ownership of Your Content to us.',
      'License. You grant BioMap a non-exclusive, worldwide, royalty-free, transferable, sublicensable license to host, store, reproduce, resize and re-encode, adapt, display, distribute and otherwise use Your Content for the purposes of (a) operating, securing and improving the Service; (b) showing it to other users and to the public as described below; and (c) supporting scientific research and conservation, including by compiling it, in whole or in aggregated form, into datasets that we or our research partners analyze or publish. For messages, the license in (a) applies and clause (b) does not.',
      'Public by design. Sightings, including photographs, recordings, notes, and the location you attach, together with your username and annotations, are visible to other users and may be visible to the public, including on the BioMap website map. Do not submit anything you are not willing to make public. You are responsible for the location precision of what you submit.',
      'Your promises. You represent and warrant that (i) you own Your Content or have all rights, licenses and permissions needed to grant the license above; (ii) Your Content, and its collection, does not violate any law, contract or third-party right, including intellectual property, privacy and publicity rights; and (iii) any person identifiable in Your Content has consented to its submission. Do not upload photographs of people.',
      'Removal. You may delete Your Content you posted at any time through the Service where the Service allows it. You may delete your account, together with the sightings and annotations you posted, in the app under Profile, then Delete Account, or ask us to do so by contacting us as described in section 21; we will handle any request as applicable law requires. Deletion does not affect copies already shared with research partners or contained in aggregated datasets, backups kept for a reasonable period, or content that others have copied.',
    ],
  },
  {
    title: '6. Community rules',
    body: [
      'You agree not to, and not to help anyone else to:',
      [
        'post anything unlawful, defamatory, harassing, threatening, hateful, sexually explicit, violent, or that exploits or endangers minors;',
        'submit sightings, species identifications or annotations that you know to be false, or that are intended to mislead, deceive researchers, manipulate the leaderboard, or degrade the data;',
        'impersonate any person, misrepresent your affiliation, or use another person\'s account;',
        'send spam, unsolicited promotions, chain messages, or repeated unwanted contact to other users;',
        'collect or scrape other users\' information, or use the Service to track, stalk or locate any person;',
        'upload malware, probe or test the security of the Service, circumvent access or rate limits, or interfere with its operation;',
        'use the Service to violate any law, regulation or third-party right, or for any commercial purpose without our written permission; or',
        'reverse engineer, decompile or extract the models or source code of the Service, except to the extent applicable law forbids this restriction.',
      ],
    ],
  },
  {
    title: '7. Wildlife and personal safety',
    body: [
      'Birding happens in the physical world. You are solely responsible for your own safety and conduct. Do not trespass, enter closed or restricted areas, or break any law or regulation to obtain a sighting. Do not disturb, chase, bait, capture or harass wildlife, and keep a respectful distance from nests, roosts and young. Do not publish the precise location of a nest or of a threatened, endangered or otherwise sensitive species where doing so could put it at risk; use a coarser location or leave it out.',
      'BioMap does not supervise or verify the places, people or conditions you encounter, and it is not responsible for any injury, loss, damage, penalty or dispute arising from your activities.',
    ],
  },
  {
    title: '8. Species identifications are suggestions',
    body: [
      'BioMap suggests bird species using machine-learning models that run on your device and using votes from other users. These suggestions are estimates. They can be wrong, incomplete or out of date, and they are shown with a confidence level that is itself an estimate. They are not expert verification, and they are provided for general interest and citizen-science purposes only.',
      'Do not rely on them for any decision where an error could cause harm or loss, including safety, health, legal, regulatory, land-management, commercial or scientific publication decisions. Verify with qualified sources before relying on any identification.',
    ],
  },
  {
    title: '9. Following, friends, messaging and notifications',
    body: [
      'Where and when the Service offers them, you may follow other users, become friends (when you follow each other), exchange messages with friends, and choose notifications. These Features are for good-faith, lawful, courteous communication about birds and the Service.',
      [
        'Following and being followed shows your profile and public activity to the other person. You may unfollow, and you may block a user at any time; a blocked user cannot message you.',
        'Messages are not end-to-end encrypted. They are stored by us, are accessible to the participants, and may be accessed by us to operate the Service, investigate reports, enforce these Terms or comply with law. Do not send sensitive information, such as passwords, financial details or government identifiers.',
        'Notifications depend on your device settings and the operating system, may be delayed or not delivered, and may be turned off at any time in the app or in your device settings. We make no promise that any notification will arrive on time or at all.',
      ],
    ],
  },
  {
    title: '10. Reporting, moderation and enforcement',
    body: [
      'You can report a sighting or an annotation in the app with the Report option (on a sighting, under the more menu; on an annotation, under its more menu), or by contacting us as described in section 21. You can also hide a user\'s content on your device at any time, and undo it under Profile, then Blocked users. We review reports and may act on them, but we are not obliged to monitor the Service or to remove any content, and we do not endorse Your Content or anyone else\'s.',
      'We may, at our discretion and without liability, remove or restrict content, remove or limit features, suspend or terminate accounts, and report unlawful activity to the appropriate authorities, including where we believe that you have violated these Terms, that content is harmful or unlawful, or that action is needed to protect users, wildlife, the Service or others. Where practicable, we will tell you why, but we are not required to.',
    ],
  },
  {
    title: '11. Privacy and location',
    body: [
      'Our Privacy Policy explains what we collect and how we use it. In short: the Service handles your email address and sign-in details, your username, the content and location you submit, device and app version information to diagnose problems, and, if you choose, notification preferences and a notification token. Your email address is not shown to other users. Location is collected only while you use the app, attached to a sighting you choose to submit, and shown as described in section 5. By using the Service you consent to this handling.',
      'Do not use BioMap to submit information about other individuals. If you believe that personal information about you has been posted without your consent, contact us and we will review it.',
    ],
  },
  {
    title: '12. Our rights and third-party components',
    body: [
      'The Service, including its software, design, text, graphics, names and logos, is owned by BioMap or its licensors and is protected by intellectual property laws. Subject to these Terms, we grant you a limited, revocable, non-exclusive, non-transferable, non-sublicensable license to install and use the app on devices you own or control, and to use the website, for your personal, non-commercial use. We reserve all rights not expressly granted.',
      'The Service includes third-party software, models and data, such as bird-identification models and open-source libraries, each subject to its own license terms, which apply to those components in place of these Terms to the extent they conflict. Nothing in these Terms grants you rights to those components beyond what their licenses allow.',
      'If you give us feedback, suggestions or ideas about the Service, you grant us a perpetual, irrevocable, worldwide, royalty-free license to use them for any purpose without obligation to you.',
    ],
  },
  {
    title: '13. Third-party services and links',
    body: [
      'The Service relies on third-party providers, including Apple, Google and Firebase, and may link to third-party sites such as reference pages about birds. We do not control and are not responsible for third-party services, their availability, content or policies, and your dealings with them are governed by their terms.',
    ],
  },
  {
    title: '14. Disclaimer of warranties',
    body: [
      'TO THE FULLEST EXTENT PERMITTED BY LAW, THE SERVICE AND ALL CONTENT AND IDENTIFICATIONS PROVIDED THROUGH IT ARE PROVIDED "AS IS" AND "AS AVAILABLE", WITHOUT WARRANTIES OF ANY KIND, WHETHER EXPRESS, IMPLIED OR STATUTORY, INCLUDING ANY IMPLIED WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, TITLE, ACCURACY AND NON-INFRINGEMENT. WE DO NOT WARRANT THAT THE SERVICE WILL BE UNINTERRUPTED, TIMELY, SECURE OR ERROR-FREE, THAT DEFECTS WILL BE CORRECTED, THAT ANY SPECIES IDENTIFICATION OR USER CONTENT IS ACCURATE OR RELIABLE, OR THAT YOUR CONTENT WILL NOT BE LOST OR ALTERED.',
      'Some jurisdictions do not allow certain warranty disclaimers, so some of the above may not apply to you. Nothing in these Terms limits any right you have under mandatory consumer-protection law that cannot be waived.',
    ],
  },
  {
    title: '15. Limitation of liability',
    body: [
      'TO THE FULLEST EXTENT PERMITTED BY LAW, BIOMAP AND ITS DEVELOPER, CONTRIBUTORS AND LICENSORS WILL NOT BE LIABLE FOR ANY INDIRECT, INCIDENTAL, SPECIAL, CONSEQUENTIAL, EXEMPLARY OR PUNITIVE DAMAGES, OR FOR ANY LOSS OF DATA, PROFITS, REVENUE, GOODWILL OR OPPORTUNITY, ARISING OUT OF OR RELATED TO THESE TERMS OR THE SERVICE, WHETHER IN CONTRACT, TORT (INCLUDING NEGLIGENCE), STRICT LIABILITY OR OTHERWISE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGES.',
      'OUR TOTAL AGGREGATE LIABILITY ARISING OUT OF OR RELATED TO THESE TERMS OR THE SERVICE WILL NOT EXCEED THE GREATER OF (A) THE AMOUNT YOU PAID US FOR THE SERVICE IN THE TWELVE MONTHS BEFORE THE CLAIM AROSE, WHICH IS ZERO IF YOU HAVE PAID NOTHING, AND (B) FIFTY U.S. DOLLARS (US $50).',
      'BIOMAP IS NOT RESPONSIBLE FOR THE CONDUCT OF ANY USER, ONLINE OR OFFLINE, OR FOR ANY CONTENT POSTED BY USERS. THESE LIMITATIONS APPLY TO THE FULLEST EXTENT PERMITTED BY APPLICABLE LAW, DO NOT EXCLUDE LIABILITY THAT CANNOT BE EXCLUDED BY LAW (SUCH AS FOR FRAUD OR WILLFUL MISCONDUCT), AND FORM AN ESSENTIAL BASIS OF THE BARGAIN BETWEEN YOU AND US.',
    ],
  },
  {
    title: '16. Indemnification',
    body: [
      'To the extent permitted by law, you agree to defend, indemnify and hold harmless BioMap and its developer, contributors and licensors from and against any claims, liabilities, damages, losses and expenses (including reasonable legal fees) arising out of or related to (a) Your Content; (b) your use of the Service in breach of these Terms; (c) your violation of any law or third-party right; or (d) your conduct toward wildlife, property or other people. We will give you prompt notice of any claim and reasonable cooperation at your expense, and we may assume control of the defense of any matter, but you may not settle it in a way that affects us without our written consent.',
    ],
  },
  {
    title: '17. Termination',
    body: [
      'You may stop using the Service at any time and may delete your account in the app under Profile, then Delete Account, or by contacting us as described in section 21. We may suspend or terminate your access at any time, with or without cause or notice, including for breach of these Terms or if we discontinue the Service.',
      'Sections 5 (license and warranties, as to content already shared), 6, 8, 12, 14 to 16, 18, 19 and 21 to 22, and any provision that by its nature should survive, will survive termination.',
    ],
  },
  {
    title: '18. Changes to the Service and these Terms',
    body: [
      'We may change, suspend or discontinue any part of the Service at any time. We may also update these Terms. If a change is material, we will give you notice in the app or by other reasonable means and will ask you to accept the updated Terms before you continue using the Service; the version you accepted and the time you accepted it are recorded. If you do not accept the updated Terms, you must stop using the Service. For other changes, continued use after the update takes effect means you accept them.',
    ],
  },
  {
    title: '19. Governing law and disputes',
    body: [
      'These Terms and any dispute arising out of or related to them or the Service are governed by the laws of the State of California, United States, without regard to its conflict-of-laws rules. Before filing a claim, each party agrees to try in good faith to resolve the dispute informally for at least thirty (30) days after written notice describing it. If a dispute is not resolved, it will be brought exclusively in the state or federal courts located in California, and each party consents to personal jurisdiction and venue there, except that either party may seek injunctive relief in any competent court to protect intellectual property or confidential information, and where mandatory law gives you the right to bring a claim in your home courts, nothing here removes it.',
      'To the extent permitted by law, any claim must be brought in an individual capacity and not as a plaintiff or class member in any purported class or representative proceeding, and any claim arising out of the Service must be filed within one (1) year after it arose or be permanently barred.',
    ],
  },
  {
    title: '20. Apple-specific terms (iOS app)',
    body: [
      'If you obtained the app from Apple\'s App Store or TestFlight, you acknowledge that these Terms are between you and BioMap only, and not with Apple Inc. ("Apple"). Apple is not responsible for the app or its content, has no obligation to provide maintenance or support for it, and, if the app fails to conform to any applicable warranty, you may notify Apple, which may refund the purchase price if any, and to the maximum extent permitted by law Apple has no other warranty obligation. As between you and us, we, not Apple, are responsible for addressing any claims about the app, including product liability, legal or regulatory compliance, and consumer-protection or intellectual-property claims.',
      'You represent that you are not located in a country subject to a U.S. Government embargo or designated as a "terrorist supporting" country, and that you are not on any U.S. Government list of prohibited or restricted parties. You must comply with applicable third-party terms when using the app. Apple and its subsidiaries are third-party beneficiaries of these Terms and, once you accept them, have the right (and are deemed to have accepted the right) to enforce them against you as a third-party beneficiary.',
    ],
  },
  {
    title: '21. Contact and reports',
    body: [
      'To report content or a user, ask a question about these Terms, request deletion of your data, or give notice of a claim, use Profile, then Report a bug or suggest a feature in the app, or contact us through the address shown on the BioMap website. Please include enough detail for us to find the content or account involved.',
    ],
  },
  {
    title: '22. General',
    body: [
      'These Terms and the Privacy Policy are the entire agreement between you and BioMap about the Service and replace any earlier understanding. If a provision is held unenforceable, it will be enforced to the maximum extent permissible and the rest will remain in effect. Our failure to enforce a provision is not a waiver of it. You may not assign these Terms without our written consent; we may assign them in connection with a transfer of the Service. You consent to receive notices from us electronically, including in the app. Headings are for convenience only and do not affect interpretation.',
    ],
  },
]
