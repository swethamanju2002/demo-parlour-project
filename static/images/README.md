# Site photography

The public site uses local stock photography stored in `static/images/public/` and `static/images/demo/`. Sources, photographer credits, licence notes, the placeholder audit, and the remaining asset acquisition list are in [credits.md](./credits.md).

## Current files and uses

| File | Dimensions | Use |
|---|---:|---|
| `public/hero-portrait.webp` | 800 x 1040 | Home/About portrait and auth background |
| `public/salon-interior.webp` | 1200 x 900 | Clearly labelled stock interior on Contact and footer |
| `public/skin-treatment.webp` | 640 x 780 | Skin category/services and editorial/gallery photo |
| `public/hair-service.webp` | 640 x 780 | Hair category/services and editorial/gallery photo |
| `public/bridal-beauty.webp` | 640 x 780 | Home hero and Bridal category/services/gallery photo |
| `public/pmu-detail.webp` | 640 x 780 | Home hero detail and PMU category/services/gallery photo |
| `public/academy-training.webp` | 900 x 675 | Academy image and category fallback |

## Seeded demo photo collection

`seed_demo` copies these local files into `media/demo/`, then assigns distinct photos to the service, category, staff, gallery, and offer records. Admin previews use the uploaded demo copy; replacing a demo field with a real upload is preserved on subsequent seed runs.

| Files | Dimensions | Intended use |
|---|---:|---|
| `demo/hero-portrait.webp`, `demo/team-01.webp`–`team-04.webp` | 1400 x 1750; team portraits 1000 x 1250 | Home/About portrait and labelled demo staff cards |
| `demo/skin-facial.webp` | 1200 x 1500 | Skin category, Hydra Facial and gallery |
| `demo/skin-glow.webp`, `skin-care.webp`, `spa-ritual.webp` | 1400 x 1750 | Skin, facial and spa services |
| `demo/hair-styling.webp` | 1400 x 1750 | Hair service and gallery |
| `demo/makeup-products.webp`, `makeup-tools.webp` | 1400 x 1750 | Makeup, PMU and bridal services |
| `demo/salon-interior.webp` | 1600 x 1100 | Contact/footer placeholder, explicitly not DQ premises |

These are demo stock photos, not photos of actual employees, salon premises, or client results. Their source/photographer details were not embedded in the optimized image files; review and record the original source URLs before redistributing this collection outside the project. See [credits.md](./credits.md) for the existing verified photo credits and the remaining salon-provided images.

The image resolver in `core/templatetags/art.py` chooses an admin-uploaded category, service, or gallery photo first, then an exact static photo, then the category's curated photo, and finally the portrait fallback. SVG files are deliberately excluded from public image resolution. Staff portraits are shown only from an explicitly curated `static/images/staff/<staff-name>.webp` slot: existing staff uploads are not displayed publicly until publication permission is confirmed. Gallery photos can be uploaded via the Gallery admin. Seeded demo gallery photos are stock inspiration, explicitly labelled as such, and are not client results.

Keep responsive crops focused on the subject and optimise images for the web (prefer WebP; aim for under 200 KB where visual quality allows). Templates set dimensions, lazy-load below-the-fold images, and use `object-fit: cover`.

## Placeholder generator

`python manage.py build_placeholder_art` still generates SVG demo artwork for the legacy slots listed in `credits.md`. Those assets are not public-facing photography and must not be presented as a completed photo integration. Do not overwrite or remove real photographs when running it.
