/** @type {import('next').NextConfig} */
// Export en pages fixes (dossier out/), servies par Cloudflare Workers. Mise en ligne : ./publier.sh
// Les redirections sont dans public/_redirects : l'export ne les gère pas.
const nextConfig = {
  output: "export",
  // Pas de serveur pour retailler les images : elles sont servies telles quelles
  images: { unoptimized: true },
};

export default nextConfig;
