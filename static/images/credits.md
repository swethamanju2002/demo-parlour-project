# Photography credits and asset requirements

The public pages now use the genuine stock photographs listed below. All seven files are local WebP assets; no SVG illustrations are used as public-facing photo replacements. Stock photos are labelled as inspiration and are not represented as DQ premises, staff, or client results.

## Integrated photographs

| Local file | Size / ratio | Page and use | Source | Photographer / credit | Licence |
|---|---:|---|---|---|---|
| `public/hero-portrait.webp` | 800 x 1040 / 10:13 | Home hero, About page, login/register background fallback | [Unsplash photo QXevDflbl8A](https://unsplash.com/photos/QXevDflbl8A) | Štefan Štefančík | Unsplash License |
| `public/salon-interior.webp` | 1200 x 900 / 4:3 | Contact fallback and public footer CTA; explicitly not DQ premises | [Unsplash photo jsuWg7IXx1k](https://unsplash.com/photos/jsuWg7IXx1k) | Greg Trowman | Unsplash License |
| `public/skin-treatment.webp` | 640 x 780 / 32:39 | Skin category/services, photo story, gallery inspiration | [Unsplash photo RbIcMsh0NSk](https://unsplash.com/photos/RbIcMsh0NSk) | Kimia Kazemi | Unsplash License |
| `public/hair-service.webp` | 640 x 780 / 32:39 | Hair category/services, photo story, gallery inspiration | [Unsplash photo Md_DhaFsnCQ](https://unsplash.com/photos/Md_DhaFsnCQ) | Lindsay Cash | Unsplash License |
| `public/bridal-beauty.webp` | 640 x 780 / 32:39 | Home hero, Bridal category/services and gallery inspiration | [Unsplash photo ohENjR9w0bk](https://unsplash.com/photos/ohENjR9w0bk) | Alok Verma | Unsplash License |
| `public/academy-training.webp` | 900 x 675 / 4:3 | Academy page and category fallback | [Unsplash photo kYXsHF7Zr6E](https://unsplash.com/photos/kYXsHF7Zr6E) | Cosmetica India Academy | Unsplash License |
| `public/pmu-detail.webp` | 640 x 780 / 32:39 | Home hero detail, PMU category/services and gallery inspiration | [Unsplash photo 9pszsLaXh7A](https://unsplash.com/photos/9pszsLaXh7A) | Chalo Garcia (`@photosbychalo`) | Unsplash License; retain the requested photographer credit |

The source pages were checked for Unsplash's free-use terms when these assets were acquired. Confirm current terms before reuse outside this project. The PMU photo page did not load during verification; its Unsplash photo ID and requested photographer credit are recorded above.

## Seeded demo photo collection

The local files in `demo/` are used for richer demo records and are copied into `media/demo/` by `python manage.py seed_demo`. They are identified throughout the UI as demo/stock inspiration; the team portraits are not represented as the actual DQ team, and the interior is not represented as the salon premises. These optimized copies contain no embedded source metadata. Their original Unsplash source URLs and photographer names must be added here before the collection is redistributed outside this project.

| Local files | Intended use |
|---|---|
| `demo/hero-portrait.webp`, `demo/team-01.webp`–`team-04.webp` | Hero/About art and demo staff portraits |
| `demo/skin-facial.webp`, `skin-glow.webp`, `skin-care.webp`, `spa-ritual.webp` | Service and gallery inspiration |
| `demo/hair-styling.webp` | Hair service and gallery inspiration |
| `demo/makeup-products.webp`, `makeup-tools.webp` | Makeup and PMU service/gallery inspiration |
| `demo/salon-interior.webp` | Clearly labelled contact/footer placeholder |

## Remaining asset acquisition list

These are intentional gaps, not completed image integrations. Do not use stock images as DQ staff portraits or claim stock imagery depicts client outcomes. Category, service, and gallery uploads are supported by the existing admin forms. Staff portraits are shown publicly only from the explicitly curated static slots below because existing staff uploads do not have documented publication permission.

| Required subject | Aspect / minimum size | Intended page | Suggested search | Destination filename |
|---|---|---|---|---|
| DQ salon exterior or authentic treatment-room interior | 4:3, 1200 x 900 | Contact page, About, footer | Salon-provided DQ Aesthetic Melur interior/exterior photo | `static/images/public/salon-interior.webp` (replace stock only after verifying it is DQ premises) |
| Founder Dhanya Q. portrait | 4:5, 800 x 1000 | Home and About team | Salon-provided approved portrait of Dhanya Q. | `static/images/staff/dhanya-q.webp` |
| Meenakshi R. portrait | 4:5, 800 x 1000 | Home and About team | Salon-provided approved portrait of Meenakshi R. | `static/images/staff/meenakshi-r.webp` |
| Priya S. portrait | 4:5, 800 x 1000 | Home and About team | Salon-provided approved portrait of Priya S. | `static/images/staff/priya-s.webp` |
| Kavya M. portrait | 4:5, 800 x 1000 | Home and About team | Salon-provided approved portrait of Kavya M. | `static/images/staff/kavya-m.webp` |
| Genuine skin treatment before/after pair | 4:5, 900 x 1100 each | Gallery, only with client consent and accurate treatment details | Salon-provided, consented facial-treatment before-and-after photos | Upload through the Gallery admin form; do not use a stock pair |
| Genuine hair treatment before/after pair | 4:5, 900 x 1100 each | Gallery, only with client consent and accurate treatment details | Salon-provided, consented hair-treatment before-and-after photos | Upload through the Gallery admin form; do not use a stock pair |
| Genuine bridal work / PMU result | 4:5, 900 x 1100 | Gallery, only with client consent | Salon-provided, consented bridal makeup or healed PMU result | Upload through the Gallery admin form; do not use a stock image as a client result |
| Academy makeup classroom | 4:3, 1200 x 900 | About / Academy | Beauty academy makeup training classroom India | `static/images/academy/classroom.webp` |
| Academy course makeup, hair, skin and bridal | 4:5, 900 x 1100 each | Academy course cards | Makeup artist training, salon hair training, facial training, bridal makeup class India | `static/images/academy/course-makeup.webp`, `course-hair.webp`, `course-skin.webp`, `course-bridal.webp` |

For staff and client photos, obtain written permission for publication. For any third-party stock photo, confirm commercial-use terms, retain its source and photographer credit, and add the exact source URL and licence to this file.

## Audit of the former illustration placeholders

The following 38 generated SVG slots remain in the repository as unused fallback/demo artwork. The public photo resolver excludes SVGs; the remaining placeholders are not an acceptable final image set. Replace with the named photographs as they become available:

- Categories (9:11): `categories/skin-care`, `hair-care`, `pmu`, `bridal-makeup`, `academy`.
- Services (9:11): `services/signature-hydra-facial`, `brightening-glow-facial`, `acne-clarity-treatment`, `haircut-and-styling`, `keratin-smoothing`, `hair-spa-repair`, `global-colour`, `microblading-brows`, `lip-blush`, `bridal-makeup-trial`, `bridal-makeup-wedding-day`, `professional-makeup-course`.
- Staff (4:5): `staff/dhanya-q`, `meenakshi-r`, `priya-s`, `kavya-m`, `default`. Use only approved real staff portraits; no stock portraits.
- Gallery (9:11): `gallery/hair`, `skin`, `bridal`, `pmu`, and `before`. Gallery category fallbacks now resolve to the integrated photographs. `before` must never be treated as an actual result.
- Academy: `academy/hero`, `classroom`, `certificate` (4:3), and `course-makeup`, `course-hair`, `course-skin`, `course-bridal` (9:11).
- Public/UI: `public/about-story` (4:3), `public/salon-interior` (4:3), `ui/placeholder` (9:11), and `ui/map-placeholder` (3:2). The map fallback is now a clearly labelled stock interior photo, never a map.

The actual DQ team photos, premises photography, academy-specific images, and consented client-result images listed above still need to be supplied by the salon or acquired with appropriate permissions.
