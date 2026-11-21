import { SITE_URL } from "../content/guides";

// Calculé une fois à la construction du site (export en pages fixes)
export const dynamic = "force-static";

export default function robots() {
  return {
    rules: [{ userAgent: "*", allow: "/" }],
    sitemap: `${SITE_URL}/sitemap.xml`,
    host: SITE_URL,
  };
}
