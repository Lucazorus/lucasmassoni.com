import { Archivo, Share_Tech_Mono } from "next/font/google";
import Script from "next/script";
import "./globals.css";

// Archivo variable : l'axe de chasse (wdth 62–125) porte les titres élargis.
const archivo = Archivo({
  subsets: ["latin"],
  axes: ["wdth"],
  variable: "--font-archivo",
  display: "swap",
});

// Share Tech Mono : réservée aux données (table de stack, chiffres, canvas).
const shareTechMono = Share_Tech_Mono({
  weight: "400",
  subsets: ["latin"],
  variable: "--font-share-tech-mono",
  display: "swap",
});

export const metadata = {
  metadataBase: new URL("https://www.lucasmassoni.com"),
  title: {
    default: "Lucas Massoni · Expert CRM, applications métier et data visualisation",
    template: "%s · Lucas Massoni",
  },
  description:
    "Lucas Massoni, consultant indépendant spécialiste Salesforce (Sales Cloud, CPQ, Revenue Cloud, Apex, Flow, LWC, CRM Analytics, Tableau) : je reprends vos données, je construis l'application dont votre métier a besoin, jusqu'aux devis, aux factures et aux tableaux de bord.",
  keywords: [
    "expert CRM",
    "consultant CRM freelance",
    "application métier sur mesure",
    "intégrateur CRM",
    "migration de données",
    "reprise de données CRM",
    "data visualisation",
    "consultant data visualisation",
    "tableau de bord sur mesure",
    "Tableau",
    "Power BI",
    "CRM Analytics",
    "devis et facturation",
    "facturation électronique",
    "quote-to-cash",
    "Salesforce freelance",
    "consultant Salesforce",
    "Salesforce CPQ",
    "Revenue Cloud",
    "automatisation des processus",
    "freelance systèmes d'information",
    "Lucas Massoni",
  ],
  authors: [{ name: "Lucas Massoni", url: "https://www.lucasmassoni.com" }],
  creator: "Lucas Massoni",
  publisher: "Lucas Massoni",
  category: "technology",
  openGraph: {
    type: "website",
    locale: "fr_FR",
    alternateLocale: "en_US",
    url: "https://www.lucasmassoni.com",
    siteName: "Lucas Massoni",
    title: "Lucas Massoni · Expert CRM, applications métier et data visualisation",
    description:
      "Je reprends vos données, je construis l'application dont votre métier a besoin, jusqu'aux devis, aux factures et aux tableaux de bord.",
  },
  twitter: {
    card: "summary_large_image",
    title: "Lucas Massoni · Expert CRM, applications métier et data visualisation",
    description:
      "Je reprends vos données, je construis l'application dont votre métier a besoin, jusqu'aux devis, aux factures et aux tableaux de bord.",
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      "max-image-preview": "large",
      "max-snippet": -1,
      "max-video-preview": -1,
    },
  },
  icons: {
    icon: "/favicon.png",
    shortcut: "/favicon.png",
    apple: "/favicon.png",
  },
  alternates: {
    canonical: "https://www.lucasmassoni.com",
    languages: {
      "fr-FR": "https://www.lucasmassoni.com",
      "en-US": "https://www.lucasmassoni.com",
    },
  },
  verification: {
    google: "ZKOJPDqJrT2abCYP06rPpbm5lbBpWbmchgAA3Aw8c0Q",
  },
};

export const viewport = {
  themeColor: "#0c1513",
  width: "device-width",
  initialScale: 1,
};

const jsonLd = {
  "@context": "https://schema.org",
  "@type": "ProfessionalService",
  name: "Lucas Massoni, expert CRM, applications métier et data visualisation",
  url: "https://www.lucasmassoni.com",
  logo: "https://www.lucasmassoni.com/logo.png",
  image: "https://www.lucasmassoni.com/opengraph-image",
  description:
    "Consultant indépendant : reprise de données, CRM et applications métier, devis et factures, tableaux de bord et data visualisation. Tous secteurs, tous outils.",
  areaServed: { "@type": "Place", name: "France" },
  knowsAbout: [
    "CRM", "Applications métier", "Migration de données", "Data visualisation",
    "Salesforce", "Sales Cloud", "Salesforce CPQ", "Revenue Cloud", "Apex", "Salesforce Flow",
    "Lightning Web Components", "CRM Analytics", "Tableau", "Power BI",
    "SQL", "Python", "API Integration", "Devis et facturation", "Facturation électronique",
    "ERP Integration", "SAP S/4HANA", "SAP BTP", "Systèmes d'information",
  ],
  sameAs: ["https://www.linkedin.com/in/lucas-massoni/"],
  founder: {
    "@type": "Person",
    name: "Lucas Massoni",
    jobTitle: "Expert CRM, applications métier et data visualisation",
    description: "Consultant indépendant spécialiste Salesforce depuis 2020 : il reprend les données de ses clients, construit l'application dont leur métier a besoin et va jusqu'aux devis, aux factures et à la data visualisation.",
    url: "https://www.lucasmassoni.com",
    sameAs: ["https://www.linkedin.com/in/lucas-massoni/"],
  },
};

export default function RootLayout({ children }) {
  return (
    <html lang="fr">
      <head>
        {/* JSON-LD Structured Data */}
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
        />
        {/* Google Analytics 4 */}
        <Script
          src="https://www.googletagmanager.com/gtag/js?id=G-VNFLBXFQ88"
          strategy="afterInteractive"
        />
        <Script id="gtag-init" strategy="afterInteractive">
          {`
            window.dataLayer = window.dataLayer || [];
            function gtag(){dataLayer.push(arguments);}
            gtag('js', new Date());
            gtag('config', 'G-VNFLBXFQ88');
          `}
        </Script>
        {/* End Google Analytics 4 */}
      </head>
      <body className={`${archivo.variable} ${shareTechMono.variable} antialiased`}>
        {children}
      </body>
    </html>
  );
}
