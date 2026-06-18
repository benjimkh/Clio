---
tags:
  - filmnet
  - business
  - feature
  - prd
categories:
  - references
  - business
aliases:
  - "Feature: Shorts"
created: 2026-06-14
cssclasses:
  - clio-native
  - business-intel
topic: features
source_repo: clio
synced_at: 2026-06-14T14:16:26+00:00
clio_mirror: false
---

# Feature: Shorts

## PRD

### Status
Draft

### Executive summary
Introduce a new catalog-driven, vertical short-form watching experience on Filmnet, inspired by YouTube Shorts and Instagram Reels. This feature will enhance viewer engagement with short clips, trailers, and marketing content.

### Current Filmnet UX (today)
Filmnet currently offers a wide range of full-length films and series, with navigation through categories, home tabs, search, and content detail pages. The platform does not have a vertical short-form watching experience or swipe-to-next functionality.

### Problem
Filmnet lacks a feature that allows viewers to easily discover and engage with short clips, trailers, and marketing content. This gap in the user experience reduces viewer engagement and limits the platform's ability to showcase diverse content formats.

### Goals
- Introduce a new catalog-driven, vertical short-form watching experience.
- Enhance viewer engagement with short clips and trailers.
- Provide a seamless user journey through discovery, play, like, comment, and continue watching.

### Non-goals
- User upload / in-app recording / creator editing (default out unless brief requests UGC).

### Feature capabilities (MVP)
- **Discovery**: Catalog of short clips, trailers, and marketing content.
- **Playing**: Vertical video playback with swipe-to-next functionality.
- **Engagement**: Like, comment, and clip lists.

### User experience (detailed)
#### Entry & discovery
1. **Home Tab**: New "Shorts" tab introduced on the home screen.
2. **Search Results**: Include a "Shorts" category in search results.

#### Watching & navigation
1. **Open**: Viewer opens the Shorts tab.
2. **Play**: Starts playing a short clip in full-screen mode.
3. **Swipe/Next**: Swipes to the next clip with a brief pause between videos.
4. **Exit**: Viewer can exit by tapping the back button or swiping left.
5. **Resume**: Resume watching from where they left off.

#### Engagement
1. **Likes & Comments**: Viewer can like and comment on each clip.
2. **Clip Lists**: View a list of clips they have liked or commented on.

#### Entitlement & edge cases
1. **Paywall**: No paywall for Shorts content.
2. **Empty State**: Display a message when there are no shorts available or the user has not liked any clips.
3. **Errors**: Handle errors gracefully with a clear message.

#### Surface-specific (Camila / Indra / KMP / Carla)
| Surface | MVP | Later Phasing |
| --- | --- | --- |
| **Camila** (web) | Implement catalog, vertical video player, swipe-to-next. | Add in-app recording and creator editing. |
| **Indra** (Android) | Implement catalog, vertical video player, swipe-to-next. | Add in-app recording and creator editing. |
| **Filmnet-KMP** (iOS) | Implement catalog, vertical video player, swipe-to-next. | Add in-app recording and creator editing. |
| **Carla** (TV) | Implement catalog, vertical video player, swipe-to-next. | Add in-app recording and creator editing. |

### Wireframe screens
List 2–4 mobile screens for Clio PNG mockups:

- **Screen 1**: Shorts Tab — Home screen with a new "Shorts" tab.
- **Screen 2**: Short Clip — Vertical video player with swipe-to-next functionality.
- **Screen 3**: Like & Comment — Viewer can like and comment on a clip.
- **Screen 4**: Clip List — List of clips the viewer has liked or commented on.

### Functional requirements
1. **FR-1**: Implement a new "Shorts" tab on the home screen.
2. **FR-2**: Display a catalog of short clips, trailers, and marketing content in the Shorts tab.
3. **FR-3**: Implement a vertical video player with swipe-to-next functionality.
4. **FR-4**: Allow viewers to like and comment on each clip.
5. **FR-5**: Display a list of clips the viewer has liked or commented on.

### Affected surfaces
- **Client apps**: Camila, Indra, Filmnet-KMP, Carla.
- **Admin panels**: Anil, Anouk, V2 Admin Panel.
- **Backend domains**: Content Management System (CMS).
- **Backend repos**:
  - `scrat/camila`
  - `scrat/indra`
  - `github/benjimkh/Filmnet-KMP`

### Acceptance criteria
- [ ] Implement a new "Shorts" tab on the home screen.
- [ ] Display a catalog of short clips, trailers, and marketing content in the Shorts tab.
- [ ] Implement a vertical video player with swipe-to-next functionality.
- [ ] Allow viewers to like and comment on each clip.
- [ ] Display a list of clips the viewer has liked or commented on.

### Dependencies
- [ ] Completion of the KMP rewrite.
- [ ] Integration with the CMS for content management.

### Competitive context
- **YouTube Shorts**: Vertical video player, swipe-to-next functionality.
- **Instagram Reels**: Similar vertical video player with swipe-to-next and engagement features.

### Risks
- **Content Management**: Ensuring the CMS can handle a large volume of short-form content.
- **User Experience**: Maintaining a seamless user experience across different surfaces.

### Owners
- **Camila**: Camila Team.
- **Indra**: Indra Team.
- **Filmnet-KMP**: KMP Team.
- **Carla**: Carla Team.

## Jira-ready

### Epic
**Summary:** Introduce a new catalog-driven, vertical short-form watching experience on Filmnet.
**Description:** This epic introduces a new "Shorts" tab with vertical video player, swipe-to-next functionality, and engagement features.
**Labels:** filmnet, clio-feature

### Stories
#### Story 1: Implement a new "Shorts" tab on the home screen.
**Description:** Add a new "Shorts" tab to the home screen, which will display a catalog of short clips, trailers, and marketing content.
**Acceptance criteria:** 
- [ ] New "Shorts" tab appears on the home screen.
- [ ] Catalog of short clips, trailers, and marketing content is displayed in the tab.
**Affected repos:** `scrat/camila`, `scrat/indra`, `github/benjimkh/Filmnet-KMP`
**Dependencies:** [Epic 1000]

#### Story 2: Implement a vertical video player with swipe-to-next functionality.
**Description:** Develop a vertical video player that allows viewers to swipe to the next clip with a brief pause between videos.
**Acceptance criteria:** 
- [ ] Vertical video player is implemented with swipe-to-next functionality.
- [ ] Brief pause between videos is implemented.
**Affected repos:** `scrat/camila`, `scrat/indra`, `github/benjimkh/Filmnet-KMP`
**Dependencies:** [Epic 1000]

#### Story 3: Allow viewers to like and comment on each clip.
**Description:** Implement functionality for viewers to like and comment on individual clips within the Shorts tab.
**Acceptance criteria:** 
- [ ] Like button is implemented for each clip.
- [ ] Comment functionality is implemented for each clip.
**Affected repos:** `scrat/camila`, `scrat/indra`, `github/benjimkh/Filmnet-KMP`
**Dependencies:** [Epic 1000]

#### Story 4: Display a list of clips the viewer has liked or commented
