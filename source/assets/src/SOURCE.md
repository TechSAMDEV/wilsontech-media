# Where the copy comes from

Every sentence on the site is the client's own, lightly edited for grammar, except the privacy and terms pages and short interface text (form labels, buttons, captions).

| Source file | Origin | Used for |
|---|---|---|
| `crawl/home-2025.txt` | wilsontechmedia.com, Wayback Machine 19 Feb 2025 | About paragraph, product suite list, ISO line, electronic products, customization, work process, six values, legal name "Wilson Technologies Multimedia Concept Ltd" |
| `crawl/home-2018.txt` | wilsontechmedia.com, 2018 snapshot | Interactive screen and digital podium descriptions, screen sizes, "We are always ready to respond to your needs", 16 Adetokunbo Ademola Crescent address |
| `crawl/home-2017.txt` | wilsontechmedia.com/Wilson/homepage.html, 2017 | Who we are, vision, mission, slogan paragraph, decade of experience, six services, FIRS/IRS installations |
| `crawl/company-profile-2025.txt` | Wilson Company Profile 2025 (PDF from the client) | All security product specs, ranges, core technology, after-sales A to G, partner facts, testimonials, phone numbers, Gmail address, trading name |
| Search result for wilsontechmedia.com/technology-solutions (live page, Oct 2026) | Search engine summary | Digital podium spec table (4K multi-touch 50 to 84 inch, Core i7, 8 GB DDR3, gooseneck microphone, USB/HDMI/VGA/LAN/XLR, electric height, cable management) |
| Downloads/profile/49inch LG video wall 3.5mm.jpg | Client file name | LG video wall line |

## Deliberately left out
- The 2017 testimonials ("What an AWESOME AWESOME AWESOME job" and five others). They read as template placeholders, and placeholder testimonials mean no testimonials.
- The 2018 line "Podium helps over 30,000+ take full control of their online reputation", which was copied from another company's website.
- "fast delivery guaranteed" from the partner profile: guarantee language.
- The 2017 team list: possibly out of date; confirm with the client before using.
- Opening hours: only found on a third-party listing.

## For the client to confirm
- Company name: the 2025 website and Google listing say "Wilson Technologies Multimedia Concept Ltd"; the 2025 profile says "Wilson Multimedia Technologies Concepts Ltd". The site uses the first as the legal name.
- Address: the profile says "Plot … Ademola Adetokunbo Crescent, Wuse 2" with no plot number; 2018 said "16 Adetokunbo Ademola Crescent". The site shows the street without a number.
- Privacy policy and terms of use: drafted for the client to approve.

## Added after the copy review
- `crawl/home-2020.txt` (Wayback 1 Nov 2020): the dealership sentence "Interested in becoming our Dealer? A long and rewarding relationship with us begins with a simple application…".
- `crawl/technology-solutions-search-2026-10-13.txt`: the digital podium specification, as reported from the client's live page.
- Profile page 8 (images, not text): thermal resolutions 384x288, 640x512, 1280x1024; icons "Cooled & Uncooled thermal sensor", "Continuously zoom lens", "Long detection distance", "Elliptical Laser spot technology", "Multi-sensor camera", "Software". Page 9: "Continuously Zoom Lens, Uncooled: 75mm-300mm zoom, Cooled: 300mm-2000mm zoom, Long Detection distance: From 1Km-40Km".
- The ISO certificate shown in the profile is issued to the partner, Hangzhou Chenquan Tech, and may have expired in April 2025. The site credits the workshop to the partner and keeps the client's own ISO line from its 2025 website.

## 31 Oct 2026: camera and surveillance removed
On Michael's instruction, every camera and surveillance product, the security page, the range card and the partner (Hangzhou Chenquan Tech) factory content were removed. The images are kept in `archive/security-assets/` and excluded from the build; build.py's guard fails if any of those words return. The Nigerian Navy crest was added to the clients, from Wikimedia Commons "Emblem of the Nigerian Navy.svg", the same source as the Army and Air Force emblems the client supplied.

## 2 Nov 2026: wilsongrc.com (the client's product site)
Crawled into `crawl/wilsongrc/` (page text, raw HTML of product pages, every image, `spec_tables.json`). Footer there reads "Copyright © Wilson Multimedia Technologies".
- Contact page: "Headquater: Plot 16, Ademola Adetokunbo street Wuse II Abuja. China office: Building A2 Aoyuan Fenghui Guangming district Shenzhen China." The site now shows "Plot 16, Adetokunbo Ademola Crescent, Wuse II" (plot number from this page and the 2018 site; street name as on the 2018 site) and the China office.
- About page: "Mr. Wilson, President/founder of Wilson Multimedia Technologies." with his photo.
- Service page: two installation photos (no captions there; the site captions them neutrally).
- Product pages: interactive boards (models 13, 15) and large interactive LED display (14) spec tables; P4 outdoor display spec table (22); conference microphone feature list (21); names and photos only for the podiums, laptop, all-in-one PC, P10 display, TVs and air conditioners.
- Left out: the "4K Camera" product (camera content is banned on this site), a display photo showing an LG logo, stock photos, the placeholder News and Customer Case pages, panel and chip supplier brand names in the spec sheets, and the microphone maker's brand name.
- The flight-case interactive board is printed with the old slogan, so that photo appears only on its own product card.
