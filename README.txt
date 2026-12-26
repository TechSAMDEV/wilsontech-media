WILSON MULTIMEDIA TECHNOLOGIES WEBSITE: HOSTING HANDOVER
Prepared 2 November 2026. Preview: https://wilsontech-media.vercel.app

Start with Wilson-Website-Handover-Guide.pdf.

site/       The finished website. Upload the contents of this folder. No build step needed.
hosting/    One settings file per host type (Vercel, Netlify/Cloudflare Pages, Apache/cPanel, nginx).
            Copy the one for your host into site/ before uploading.
database/   SQL that recreates the enquiries table on your own Supabase project.
source/     What generates site/: copy, styles, images, fonts, the client's source material and test tools.

Before launch: set the domain (guide section 4) and switch the contact forms to your own backend (guide section 5).
