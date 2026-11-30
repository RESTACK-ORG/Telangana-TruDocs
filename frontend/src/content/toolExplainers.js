// SEO-style explainer copy shown below a tool once it's selected (TruDocs-ui-v3),
// modeled on Maharashtra-TruDocs' content/toolExplainers.js. One entry per
// tool id in tools.js (Land Details is 'pattadar-passbook' there).
export const TOOL_EXPLAINERS = {
  'pattadar-passbook': {
    name: 'Land Details record',
    overview: 'Land Details pulls a parcel\'s agricultural land record from Bhu Bharati, the Telangana revenue department\'s digitised land register, showing current ownership and classification for a survey or khata number.',
    whatItShows: 'The record shows the registered pattadar (owner), survey/sub-division number, khata number, land classification, nature and extent, the passbook number, the land status and the survey number\'s market value.',
    whyHard: [
      'The portal needs the village, then its own survey-number list, then a khata number cascaded from that survey — three dependent look-ups with no single combined search box.',
      'A second, unrelated search mode (passbook number + last 4 digits of Aadhaar) exists on the same portal for people who only have their physical passbook, with different required fields entirely.',
    ],
  },
  'registered-document': {
    name: 'Registered Document record',
    overview: 'Since November 2020, farm land in Telangana is registered by the Tahsildar, acting as joint sub-registrar, on Dharani and now Bhu Bharati. Registered Document looks up one of those registrations by its document number, year and office.',
    whatItShows: 'The details Bhu Bharati holds for that registered document, exactly as the portal shows them.',
    whyHard: [
      'These registrations are not in the Registration department\'s EC search, which also needs a login, so a farm-land transaction since 2020 has to be looked up here, one document at a time.',
      'The portal needs the exact document number, year, district and Tahsildar office, plus a security picture, and clears the whole form after every search.',
    ],
  },
  adangal: {
    name: 'Adangal (Pahani) extract',
    overview: 'The Adangal, also called Pahani, is the village-level crop and cultivation register for agricultural land in Telangana, recording who cultivates a survey number and what is grown on it each season.',
    whatItShows: 'Ownership and tenancy for the survey number, the crop/usage pattern recorded for the land, and the village, mandal and district it falls under.',
    whyHard: [
      'The portal needs the village first, and its own survey and khata lists now come back empty for every village, so the number has to be typed in exactly as the record has it.',
      'Hyderabad\'s entries are organised by division rather than by village/mandal, so the same form has to branch for the city.',
    ],
  },
  'ghmc-mutation': {
    name: 'GHMC Mutation status',
    overview: 'Mutation status tracks whether a Hyderabad (GHMC) property\'s ownership transfer has been formally updated in the municipal assessment records after a sale or inheritance.',
    whatItShows: 'Whether a mutation application for the given assessment number is pending, approved or rejected, and its current stage in GHMC\'s process.',
    whyHard: [
      'Only a bare assessment number is accepted — there\'s no name or address search, so the number has to be sourced from an existing tax receipt or notice first.',
      'GHMC publishes this purely as a status lookup, with no printable certificate of its own to download.',
    ],
  },
  'ghmc-property-tax': {
    name: 'GHMC Property Tax record',
    overview: 'GHMC Property Tax covers the municipal property tax ledger for properties inside Hyderabad\'s Greater Hyderabad Municipal Corporation limits, searched by PTIN within a circle.',
    whatItShows: 'Owner details, assessed property value, tax demanded and paid for the PTIN, and the GHMC circle the property is assessed under.',
    whyHard: [
      'The portal partitions all of Hyderabad into dozens of numbered circles, and a PTIN search only resolves within the circle it\'s entered under — pick the wrong circle and the portal reports nothing.',
      'GHMC\'s own site does not expose a lookup by door number or owner name, only by PTIN, unlike the CDMA towns outside Hyderabad.',
    ],
  },
  'cdma-tax-receipt': {
    name: 'Property Tax Receipt (CDMA)',
    overview: 'CDMA Tax Receipt covers property tax for every Telangana town outside Hyderabad — i.e. every municipality or corporation under the Commissioner & Director of Municipal Administration, not GHMC.',
    whatItShows: 'Owner and property details, tax dues, and every historical tax receipt on file, each downloadable as the government\'s own official PDF.',
    whyHard: [
      'A PTIN is 10 digits and only appears on an existing paper receipt or notice, so first-time users with no prior receipt have no way to look one up directly.',
      'The fallback — searching by door number or owner name within a chosen town — can return several properties with similar names, each needing to be opened individually to confirm the right one.',
      'Each receipt is generated by the portal on demand rather than stored ready-made, so fetching an older receipt can take noticeably longer than the PTIN look-up itself.',
    ],
  },
  'building-permission': {
    name: 'Building Permission (TG-bPASS)',
    overview: 'Building Permission looks up a construction or building-plan approval filed on the old TG-bPASS portal — the single-window system Telangana used for building permissions before BuildNow replaced it.',
    whatItShows: 'Application status, approval type, survey/plot details, the town the application was filed in, and the official permit or approval letters issued for it.',
    whyHard: [
      'TG-bPASS was retired in favour of BuildNow in December 2025, so only applications filed before that cut-off are reachable here — anything newer has to be looked up on BuildNow instead.',
      'The old portal\'s search by place is unreliable: its town list is broken and every filter has to match exactly, so the dependable way in is the exact file number, as printed on the acknowledgement and the letters.',
    ],
  },
  'survey-map': {
    name: 'Survey Map',
    overview: 'Survey Map draws a single survey number\'s legal boundary over satellite imagery, using TGRAC\'s digitised village maps, so a parcel\'s shape, neighbours and area can be checked visually.',
    whatItShows: 'The parcel\'s traced outline and corner GPS points, its approximate area in acres/guntas and square metres, and its immediate neighbouring survey numbers for context.',
    whyHard: [
      'TGRAC has digitised villages to two different map standards (an older 2.5 m survey and a newer, much sharper one); older villages can be off by 20–50 metres from their true position, and the portal gives no simple way to tell which standard a given village uses without opening it.',
      'The government map server takes from about 13 seconds to a minute to find a village\'s parcels the first time, and there\'s no combined search across all districts.',
    ],
  },
  'market-value': {
    name: 'Land Market Value',
    overview: 'Market Value is the official government land rate — the per-square-yard value the Registration Department uses to calculate stamp duty — looked up by village, or by locality for Hyderabad.',
    whatItShows: 'The notified rate per square yard for the location, its effective date, and the ward-block or locality it applies to.',
    whyHard: [
      'Hyderabad is priced by locality name rather than by village/mandal like the rest of the state, so the same tool needs an entirely separate search flow just for the city.',
      'Hyderabad localities are found by typing at least 3 letters, and the portal matches only the start of its own spelling of the name, so a locality written differently returns nothing.',
    ],
  },
  'prohibited-lands': {
    name: 'Prohibited Lands (Section 22-A) list',
    overview: 'Section 22-A of the Registration Act lets the government bar specific categories of land — government, assigned, endowment, forest and similar — from being registered at all; this tool checks whether a village\'s land falls into any of those categories.',
    whatItShows: 'Which of the official 22-A(1) categories apply to agricultural and non-agricultural land in the selected village, each category\'s official list as a PDF, and a survey-wise list of every affected parcel with its order number and SRO.',
    whyHard: [
      'The underlying survey-wise list can hold thousands of rows for a large area like Hyderabad and the portal only serves it as one long table per category, often taking up to a minute to load in full.',
      'Not every category is published online: the Waqf and Endowment lists aren\'t on the portal at all, and others show only a note that they are under review.',
    ],
  },
  'village-map': {
    name: 'Village Map',
    overview: 'Village Map lays out an entire village\'s set of agricultural survey numbers over satellite imagery at once, rather than one parcel at a time like Survey Map.',
    whatItShows: 'Every surveyed parcel\'s boundary and survey number across the whole village, zoomable to read individual numbers in dense areas, plus a downloadable PDF of the full village map.',
    whyHard: [
      'A village\'s first map render can take up to a minute since it assembles every parcel in the village from TGRAC\'s source data on demand — there\'s no pre-rendered image ready to serve instantly.',
      'As with Survey Map, villages drawn from the department\'s older map standard can be positioned 20–50 metres off true GPS position, which the portal gives no warning about up front.',
    ],
  },
  'hydra-ftl-map': {
    name: 'Hydra FTL Map',
    overview: 'HYDRAA/HMDA\'s Full Tank Level (FTL) maps define a lake\'s legal water-spread boundary and its mandatory buffer zone around Hyderabad — this tool finds a lake and shows its notified maps and nearby survey numbers.',
    whatItShows: 'The lake\'s FTL and buffer-zone boundary maps, whether its notification is still preliminary or has been finalised, survey numbers that fall inside the boundary or buffer, and the government\'s separate survey of encroached water bodies in that lake\'s village.',
    whyHard: [
      'HMDA does not assign its lakes the same ID system the government\'s broader water-bodies survey uses, so a lake found in one list often cannot be automatically matched to the same lake in the other — it has to be matched by name, size, or location on the map by eye.',
      'A lake with only a preliminary notification has no final, legally settled boundary yet, so its buffer-zone extent (30 m for lakes over 10 hectares, 9 m for smaller ones) can still change.',
    ],
  },
  'rera-certificate': {
    name: 'RERA Certificate',
    overview: 'The TG-RERA certificate is the real estate regulator\'s official registration proof for a project, confirming it has been registered (and any extensions granted) under the Real Estate (Regulation and Development) Act.',
    whatItShows: 'The project\'s registration certificate, any extension or special 4-month extension certificates issued for it, the promoter\'s name, and when the listing was last updated.',
    whyHard: [
      'Project, promoter and registration-number searches each use different matching rules on the official site, and a project can be registered under a promoter name that differs from its public marketing name.',
      'Only a capped number of matching projects are shown at once — a common name returns a "showing N of total" result that needs narrowing with more specific words to find the right one.',
    ],
  },
}
