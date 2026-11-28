// Tout le contenu du site, FR et EN.
// Les `key` des offres et les `anchor` du film sont des identifiants stables
// (repères exportés depuis Blender, ancres de page), les textes sont libres.

const EMAIL = "lucas.massoni.contact@gmail.com";
const LINKEDIN = "https://www.linkedin.com/in/lucas-massoni/";

// Guides rangés par problème (les guides sont écrits en français).
const GUIDE_GROUPS = {
  donnees: [
    "comment-migrer-ses-donnees-vers-salesforce",
    "comment-charger-des-donnees-dans-salesforce",
    "comment-supprimer-les-doublons-dans-salesforce",
    "comment-integrer-salesforce-avec-sap",
  ],
  application: [
    "comment-automatiser-salesforce-flow-ou-apex",
    "pourquoi-mon-salesforce-cpq-est-devenu-ingerable",
  ],
  devis: [
    "comment-faire-des-devis-dans-salesforce",
    "facturation-electronique-obligatoire-salesforce-erp",
    "salesforce-revenue-cloud-c-est-quoi-faut-il-quitter-cpq",
    "comment-migrer-de-salesforce-cpq-vers-revenue-cloud",
    "comment-gerer-devis-contrats-et-facturation-avec-revenue-cloud",
  ],
  dataviz: [
    "comment-faire-un-tableau-de-bord-commercial-salesforce",
    "quels-kpi-suivre-pour-piloter-une-equipe-commerciale",
    "comment-connecter-salesforce-a-power-bi",
  ],
  cadrage: ["combien-coute-un-consultant-salesforce-freelance"],
};

export const translations = {
  fr: {
    name: "Lucas Massoni",
    email: EMAIL,
    linkedin: LINKEDIN,
    nav: {
      services: "Services",
      approach: "Approche",
      stack: "Stack",
      guides: "Guides",
      contact: "Contact",
      menu: "Menu",
      close: "Fermer",
      switchLang: "Switch to English",
    },
    hero: {
      kicker: "Expert CRM, applications métier et data visualisation",
      title: "Votre métier, votre application.",
      subtitle:
        "Je prends vos données, d'où qu'elles viennent, et j'en fais l'outil dont vos équipes ont besoin : CRM, application métier, devis, factures et tableaux de bord.",
      meta: "Consultant indépendant, spécialiste Salesforce depuis 2020. En France, sur site ou à distance.",
      ctaPrimary: "Parler de votre projet",
      ctaSecondary: "Voir les services",
      scroll: "Faites défiler : le film avance avec vous.",
    },
    film: {
      label: "Le film : de vos données à vos chiffres",
      skip: "Passer le film",
      moments: [
        {
          anchor: "desordre",
          title: "Chaque métier a ses données. Et son désordre.",
          text: "Fichiers Excel, exports, carnets, mails : partout, les mêmes informations en double, en retard ou introuvables.",
        },
        {
          anchor: "doublon",
          title: "Je pars de votre métier.",
          text: "J'écoute comment vous travaillez, puis je range vos données avec vos mots à vous : chantiers, interventions, clients. Les doublons sont fusionnés, les trous comblés.",
        },
        {
          anchor: "compteur",
          title: "Puis je reprends tout, lot par lot.",
          text: "Les données entrent dans le nouvel outil par lots. Chaque chargement est journalisé, et un retour arrière est prêt.",
        },
        {
          anchor: "titre",
          title: "Votre application, faite pour votre métier.",
          text: "Une liste, une fiche, les bons boutons : l'outil parle votre langue. Patients, tournées, biens à louer : le métier change, la méthode reste.",
        },
        {
          anchor: "impulsion",
          title: "L'outil travaille seul.",
          text: "Relances, validations, plannings, alertes : ce qui se faisait à la main se déclenche tout seul.",
        },
        {
          anchor: "total",
          title: "Le devis se calcule, la facture part.",
          text: "Prix, remises, conditions : le devis se fait en quelques minutes. Signé, il devient une facture conforme à la facturation électronique, envoyée à votre comptabilité ou à votre ERP.",
        },
        {
          anchor: "kpi",
          title: "Vous voyez enfin vos chiffres.",
          text: "Chiffre d'affaires, marge, délais, conversion : les indicateurs se calculent sur des données justes et se mettent à jour seuls.",
        },
        {
          anchor: "carte",
          title: "Et je les montre sous la forme qui parle.",
          text: "Une courbe pour suivre, une carte pour situer, une jauge pour alerter, une matrice pour comparer. Dans Tableau, Power BI, CRM Analytics ou sur mesure.",
        },
        {
          title: "Quel que soit votre métier.",
          text: "Je mène le projet de bout en bout, ou j'interviens là où ça coince.",
          zones: [
            { anchor: "zone1", label: "Reprendre les données", href: "#service-migration" },
            { anchor: "zone2", label: "Construire l'application", href: "#service-dev" },
            { anchor: "zone3", label: "Devis et factures", href: "#service-cpq" },
            { anchor: "zone4", label: "Data visualisation", href: "#service-analytics" },
          ],
        },
      ],
    },
    chain: {
      files: "Fichiers",
      migration: "Migration",
      migrationSub: "audit, mapping, dédoublonnage",
      sapSub: "S/4HANA · BTP · ABAP",
      analytics: "Analytics",
      analyticsSub: "Tableau, CRM Analytics",
      decision: "Décision",
      decisionSub: "KPIs fiables",
    },
    viz: {
      source: "Source",
      dedupe: "Doublons",
      batch: "Batch 7 / 8",
      rollback: "Rollback prêt",
      kpi1: "Marge",
      kpi2: "Pipeline",
      kpi3: "Fiabilité",
      quote: "Devis",
      q1: "Licences × 120",
      q2: "Support premium",
      q3: "Remise volume",
      total: "Total",
      signed: "Signé",
      trigger: "Création",
      decisionQ: "> 50 k€ ?",
      action: "Validation",
      web: "Portail web",
      files: "Fichiers",
    },
    services: {
      title: "Ce que je fais.",
      lead: "Vos données arrivent de partout. Je les reprends, je les range dans Salesforce, je les relie à votre ERP et j'en tire les tableaux de bord qui servent à décider.",
      items: [
        {
          key: "cpq",
          title: "Salesforce CPQ & Revenue Cloud",
          desc: "Catalogue, règles de prix, bundles et abonnements. J'automatise le cycle complet, du devis à la facture.",
          deliverables: ["Catalogue, règles de prix et bundles", "Templates de devis et circuits d'approbation", "Documentation de paramétrage"],
        },
        {
          key: "analytics",
          title: "Tableau & Analytics",
          desc: "Des dashboards Tableau ou CRM Analytics pour la direction et les équipes opérationnelles, avec des indicateurs définis avec elles.",
          deliverables: ["Modèle de données et définitions de KPIs validées", "Dashboards Tableau ou CRM Analytics", "Documentation et formation des utilisateurs"],
        },
        {
          key: "migration",
          title: "Data Migration Salesforce",
          desc: "Audit des sources, mapping des champs, staging SQL, dédoublonnage, chargements par lots et bascule avec un plan de retour arrière.",
          tag: "1,5 M de documents migrés sur la dernière mission",
          deliverables: ["Audit des données et plan de migration", "Scripts de chargement et journal d'exécution", "Recette, rapport d'écarts et plan de rollback"],
        },
        {
          key: "dev",
          title: "Apex, Flow & LWC",
          desc: "Automatisations, intégrations REST et SOAP, logique métier en Apex et composants Lightning sur mesure.",
          deliverables: ["Classes Apex testées, couverture supérieure à 85 %", "Flows documentés et versionnés", "Composants LWC et intégrations API"],
        },
        {
          key: "sap",
          title: "Intégration SAP & ERP",
          desc: "S/4HANA, Fiori, SAP BTP, ABAP. Connecteurs entre SAP et le reste du système d'information, migrations cross-ERP.",
          deliverables: ["Cartographie des flux entre SAP et le SI", "Connecteurs et mappings de données", "Plan de bascule cross-ERP"],
        },
        {
          key: "mobile",
          title: "Applications mobiles & produits web",
          desc: "Conception et développement d'apps iOS et Android et de sites web, jusqu'à la mise en ligne.",
        },
        {
          key: "content",
          title: "Création de contenu",
          desc: "Des vidéos courtes sur l'actualité, expliquée avec des chiffres, publiées sur Instagram sous le nom Ça compte.",
        },
      ],
    },
    approach: {
      title: "Comment se passe une mission.",
      lead: "Toujours les trois mêmes étapes. Vous savez à chaque moment ce qui est fait et ce qui reste à faire.",
      steps: [
        { title: "Cadrage", desc: "On fait le point sur l'existant et on fixe le périmètre. Vous avez un prix et une date avant que je commence à développer." },
        { title: "Développement", desc: "Je livre par petits lots, avec une démo à chaque fois. Vos équipes testent chaque lot avant qu'on passe au suivant." },
        { title: "Passation", desc: "Je forme les utilisateurs, je laisse une documentation et je reste joignable après la mise en production. Ensuite, vos équipes continuent sans moi." },
      ],
      deliverablesLabel: "Livrables",
      viz: {
        existing: "Existant", scope: "Périmètre", price: "Prix", priceVal: "Forfait", date: "Date", dateVal: "15/01", agreed: "Validé",
        lot: "Lot", demo: "Démo", tested: "Testé",
        doc: "Documentation", training: "Formation", status: "Statut", uat: "Recette", live: "En prod.", support: "Support",
      },
    },
    stack: {
      title: "Stack technique",
      lead: "Les technologies sur lesquelles j'interviens, et ce que j'en fais.",
      groups: [
        {
          title: "Salesforce",
          items: [
            { name: "Salesforce", desc: "Configuration, administration, personnalisation." },
            { name: "Revenue Cloud", desc: "Catalogue, tarification, abonnements et facturation." },
            { name: "CPQ", desc: "Devis complexes, du chiffrage à la signature." },
            { name: "Apex", desc: "Logique métier et intégrations serveur." },
            { name: "Flow", desc: "Automatisation no-code et low-code." },
            { name: "LWC", desc: "Composants d'interface Lightning." },
            { name: "API / JSON", desc: "Intégrations REST et SOAP." },
          ],
        },
        {
          title: "SAP",
          items: [
            { name: "SAP", desc: "Customisation et automatisation des process." },
            { name: "S/4HANA", desc: "Finance, logistique, supply chain." },
            { name: "ABAP", desc: "Développement back-end ERP." },
            { name: "Fiori", desc: "Interface SAP en HTML5 et UI5." },
            { name: "SAP BTP", desc: "Intégrations cloud et services data." },
          ],
        },
        {
          title: "Analytics & Data",
          items: [
            { name: "Tableau", desc: "Dashboards interactifs." },
            { name: "CRM Analytics", desc: "Analytics natif Salesforce." },
            { name: "SQL", desc: "Staging, audit, migration." },
            { name: "Python", desc: "Scripts de migration et contrôles qualité." },
          ],
        },
      ],
    },
    guides: {
      label: "Guides",
      title: "Les questions qu'on me pose avant un projet.",
      lead: "Des guides écrits à partir de mes missions, rangés par problème.",
      groups: [
        { title: "Reprendre les données", slugs: GUIDE_GROUPS.donnees },
        { title: "Construire l'application", slugs: GUIDE_GROUPS.application },
        { title: "Devis et factures", slugs: GUIDE_GROUPS.devis },
        { title: "Data visualisation", slugs: GUIDE_GROUPS.dataviz },
        { title: "Cadrer une mission", slugs: GUIDE_GROUPS.cadrage },
      ],
      read: "Lire le guide",
      all: "Tous les guides",
      minutes: "min de lecture",
    },
    contact: {
      label: "Contact",
      title: "Parlons de votre métier.",
      subtitle: "Décrivez votre situation en quelques lignes : vos outils, vos données, ce qui coince. Je réponds sous 24 heures.",
      email: "Écrire un email",
      linkedin: "LinkedIn",
      note: "En France, sur site ou à distance, en français et en anglais.",
    },
    footer: {
      rights: "© {year} Lucas Massoni. Tous droits réservés.",
      tagline: "Expert CRM, applications métier et data visualisation",
      navLabel: "Navigation",
      contactLabel: "Contact",
      links: [
        { label: "Email", url: `mailto:${EMAIL}` },
        { label: "LinkedIn", url: LINKEDIN },
      ],
    },
  },

  en: {
    name: "Lucas Massoni",
    email: EMAIL,
    linkedin: LINKEDIN,
    nav: {
      services: "Services",
      approach: "Approach",
      stack: "Stack",
      guides: "Guides",
      contact: "Contact",
      menu: "Menu",
      close: "Close",
      switchLang: "Passer en français",
    },
    hero: {
      kicker: "CRM, business applications and data visualisation expert",
      title: "Your business, your application.",
      subtitle:
        "I take your data, wherever it comes from, and turn it into the tool your teams need: CRM, business application, quotes, invoices and dashboards.",
      meta: "Independent consultant, Salesforce specialist since 2020. Based in France, on site or remote.",
      ctaPrimary: "Discuss your project",
      ctaSecondary: "See the services",
      scroll: "Scroll: the film moves with you.",
    },
    film: {
      label: "The film: from your data to your figures",
      skip: "Skip the film",
      moments: [
        {
          anchor: "desordre",
          title: "Every business has its data. And its mess.",
          text: "Excel files, exports, notebooks, emails: everywhere, the same information duplicated, out of date or impossible to find.",
        },
        {
          anchor: "doublon",
          title: "I start from how you work.",
          text: "I listen to how you work, then I organise your data in your own words: sites, jobs, customers. Duplicates are merged, gaps are filled.",
        },
        {
          anchor: "compteur",
          title: "Then I move everything, batch by batch.",
          text: "The data enters the new tool in batches. Every load is logged, and a rollback is ready.",
        },
        {
          anchor: "titre",
          title: "Your application, built for your business.",
          text: "A list, a record, the right buttons: the tool speaks your language. Patients, delivery rounds, rental properties: the business changes, the method stays.",
        },
        {
          anchor: "impulsion",
          title: "The tool works on its own.",
          text: "Reminders, approvals, schedules, alerts: what used to be done by hand now triggers by itself.",
        },
        {
          anchor: "total",
          title: "The quote adds up, the invoice goes out.",
          text: "Prices, discounts, terms: the quote takes a few minutes. Once signed, it becomes an e-invoicing compliant invoice, sent to your accounting or your ERP.",
        },
        {
          anchor: "kpi",
          title: "At last, you see your figures.",
          text: "Revenue, margin, lead times, conversion: the indicators are computed on clean data and update themselves.",
        },
        {
          anchor: "carte",
          title: "And I show them in the shape that speaks.",
          text: "A line to follow, a map to locate, a gauge to warn, a matrix to compare. In Tableau, Power BI, CRM Analytics or custom-built.",
        },
        {
          title: "Whatever your business.",
          text: "I run the project end to end, or I step in where things get stuck.",
          zones: [
            { anchor: "zone1", label: "Migrating the data", href: "#service-migration" },
            { anchor: "zone2", label: "Building the application", href: "#service-dev" },
            { anchor: "zone3", label: "Quotes and invoices", href: "#service-cpq" },
            { anchor: "zone4", label: "Data visualisation", href: "#service-analytics" },
          ],
        },
      ],
    },
    chain: {
      files: "Files",
      migration: "Migration",
      migrationSub: "audit, mapping, dedupe",
      sapSub: "S/4HANA · BTP · ABAP",
      analytics: "Analytics",
      analyticsSub: "Tableau, CRM Analytics",
      decision: "Decision",
      decisionSub: "Reliable KPIs",
    },
    viz: {
      source: "Source",
      dedupe: "Dupes",
      batch: "Batch 7 / 8",
      rollback: "Rollback ready",
      kpi1: "Margin",
      kpi2: "Pipeline",
      kpi3: "Reliability",
      quote: "Quote",
      q1: "Licences × 120",
      q2: "Premium support",
      q3: "Volume discount",
      total: "Total",
      signed: "Signed",
      trigger: "Created",
      decisionQ: "> 50 k€ ?",
      action: "Validation",
      web: "Web portal",
      files: "Files",
    },
    services: {
      title: "What I do.",
      lead: "Your data comes from everywhere. I migrate it, organise it in Salesforce, connect it to your ERP and turn it into the dashboards you make decisions with.",
      items: [
        {
          key: "cpq",
          title: "Salesforce CPQ & Revenue Cloud",
          desc: "Catalogue, pricing rules, bundles and subscriptions. I automate the whole cycle, from quote to invoice.",
          deliverables: ["Catalogue, pricing rules and bundles", "Quote templates and approval workflows", "Configuration documentation"],
        },
        {
          key: "analytics",
          title: "Tableau & Analytics",
          desc: "Tableau or CRM Analytics dashboards for leadership and operations, with metrics defined together with them.",
          deliverables: ["Data model and validated KPI definitions", "Tableau or CRM Analytics dashboards", "Documentation and user training"],
        },
        {
          key: "migration",
          title: "Salesforce Data Migration",
          desc: "Source audit, field mapping, SQL staging, deduplication, batch loading and a cut-over with a rollback plan.",
          tag: "1.5M documents migrated on the latest engagement",
          deliverables: ["Data audit and migration plan", "Loading scripts and execution log", "Acceptance testing, gap report and rollback plan"],
        },
        {
          key: "dev",
          title: "Apex, Flow & LWC",
          desc: "Automations, REST and SOAP integrations, business logic in Apex and custom Lightning components.",
          deliverables: ["Tested Apex classes, coverage above 85%", "Documented, versioned Flows", "LWC components and API integrations"],
        },
        {
          key: "sap",
          title: "SAP & ERP integration",
          desc: "S/4HANA, Fiori, SAP BTP, ABAP. Connectors between SAP and the rest of the information system, cross-ERP migrations.",
          deliverables: ["Map of flows between SAP and the IS", "Connectors and data mappings", "Cross-ERP cut-over plan"],
        },
        {
          key: "mobile",
          title: "Mobile apps & web products",
          desc: "Design and development of iOS and Android apps and websites, all the way to launch.",
        },
        {
          key: "content",
          title: "Content creation",
          desc: "Short videos about the news, explained with numbers, published on Instagram as Ça compte.",
        },
      ],
    },
    approach: {
      title: "How an engagement works.",
      lead: "Always the same three steps. At any point you know what is done and what is left.",
      steps: [
        { title: "Scoping", desc: "We review what you have and fix the scope. You get a price and a date before I start building." },
        { title: "Build", desc: "I ship in small batches, with a demo each time. Your teams test each batch before we move on." },
        { title: "Handover", desc: "I train the users, leave documentation and stay reachable after go-live. After that, your teams carry on without me." },
      ],
      deliverablesLabel: "Deliverables",
      viz: {
        existing: "Current", scope: "Scope", price: "Price", priceVal: "Fixed", date: "Date", dateVal: "15/01", agreed: "Agreed",
        lot: "Batch", demo: "Demo", tested: "Tested",
        doc: "Documentation", training: "Training", status: "Status", uat: "Testing", live: "Live", support: "Support",
      },
    },
    stack: {
      title: "Tech stack",
      lead: "The technologies I work with, and what I do with them.",
      groups: [
        {
          title: "Salesforce",
          items: [
            { name: "Salesforce", desc: "Configuration, administration, customisation." },
            { name: "Revenue Cloud", desc: "Catalogue, pricing, subscriptions and billing." },
            { name: "CPQ", desc: "Complex quotes, from pricing to signature." },
            { name: "Apex", desc: "Business logic and server-side integrations." },
            { name: "Flow", desc: "No-code and low-code automation." },
            { name: "LWC", desc: "Lightning UI components." },
            { name: "API / JSON", desc: "REST and SOAP integrations." },
          ],
        },
        {
          title: "SAP",
          items: [
            { name: "SAP", desc: "Process customisation and automation." },
            { name: "S/4HANA", desc: "Finance, logistics, supply chain." },
            { name: "ABAP", desc: "ERP back-end development." },
            { name: "Fiori", desc: "SAP UI in HTML5 and UI5." },
            { name: "SAP BTP", desc: "Cloud integrations and data services." },
          ],
        },
        {
          title: "Analytics & Data",
          items: [
            { name: "Tableau", desc: "Interactive dashboards." },
            { name: "CRM Analytics", desc: "Native Salesforce analytics." },
            { name: "SQL", desc: "Staging, auditing, migration." },
            { name: "Python", desc: "Migration scripts and quality checks." },
          ],
        },
      ],
    },
    guides: {
      label: "Guides",
      title: "The questions I get before a project.",
      lead: "Guides written from my engagements, grouped by problem. They are in French.",
      groups: [
        { title: "Migrating the data", slugs: GUIDE_GROUPS.donnees },
        { title: "Building the application", slugs: GUIDE_GROUPS.application },
        { title: "Quotes and invoices", slugs: GUIDE_GROUPS.devis },
        { title: "Data visualisation", slugs: GUIDE_GROUPS.dataviz },
        { title: "Scoping a mission", slugs: GUIDE_GROUPS.cadrage },
      ],
      read: "Read the guide",
      all: "All guides",
      minutes: "min read",
    },
    contact: {
      label: "Contact",
      title: "Let's talk about your business.",
      subtitle: "Describe your situation in a few lines: your tools, your data, what gets stuck. I reply within 24 hours.",
      email: "Send an email",
      linkedin: "LinkedIn",
      note: "In France, on site or remote, in French and in English.",
    },
    footer: {
      rights: "© {year} Lucas Massoni. All rights reserved.",
      tagline: "CRM, business applications and data visualisation expert",
      navLabel: "Navigation",
      contactLabel: "Contact",
      links: [
        { label: "Email", url: `mailto:${EMAIL}` },
        { label: "LinkedIn", url: LINKEDIN },
      ],
    },
  },
};
