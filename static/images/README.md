# Site images

```
static/images/
  public/       hero-portrait.jpg, salon-interior, about-story           (homepage, about, login/register panel)
  categories/   <category-slug>      skin-care, hair-care, pmu, bridal-makeup, academy
  services/     <service-slug>       one per service, e.g. signature-hydra-facial
  staff/        <name-slug>          e.g. dhanya-q  (+ default)
  gallery/      hair, skin, bridal, pmu, before      (fallbacks for gallery items with no upload)
  academy/      hero, classroom, certificate, course-makeup, course-hair, course-skin, course-bridal
  ui/           dq-logo.png, placeholder             (global fallback)
  credits.md    source, photographer and licence for every photo you add
```

## How an image is chosen
1. A file uploaded in the admin panel (service, category, staff photo, gallery item) always wins.
2. Otherwise a photo with the slot's name in this folder: `.webp`, `.jpg`, `.jpeg` or `.png`.
3. Otherwise the generated placeholder `<slot>.svg`.
4. Otherwise `ui/placeholder.svg`.

So to replace a placeholder, save the photo next to it with the same base name, for example
`static/images/services/lip-blush.jpg`. Refresh (and run `collectstatic` on a live server). Nothing else to edit.
The tags that do this live in `core/templatetags/art.py`.

## Sizes
| Folder | Aspect | Export at |
|---|---|---|
| categories, services, gallery, academy/course-* | 9:11 portrait | 900 x 1100 |
| staff | 4:5 portrait | 800 x 1000 |
| public/hero-portrait | 4:5.2 portrait | 1000 x 1300 |
| public/salon-interior, public/about-story, academy/hero, classroom, certificate | 4:3 landscape | 1200 x 900 |

Keep each file under about 200 KB (WebP or optimised JPEG). Every image slot uses `object-fit: cover`,
so keep the subject in the centre.

## Regenerating the placeholders
`python manage.py build_placeholder_art` rewrites only `.svg` files and creates `credits.md` once. Photos are never touched.
If the demo data still shows old random images, run `python manage.py use_static_art --dry-run`, then without `--dry-run`.

## Rules for photos
Only add photos whose licence allows commercial use (Unsplash and Pexels do, check their current terms), record each one in
`credits.md`, and never use identifiable real people for staff or client slots without their written permission.
