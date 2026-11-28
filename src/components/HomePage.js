"use client";

import { useEffect, useState } from "react";
import { motion, MotionConfig } from "framer-motion";
import { ArrowRight, Check, Mail, Linkedin } from "lucide-react";
import SiteNav from "./SiteNav";
import SiteFooter from "./SiteFooter";
import ScrollFilm from "./ScrollFilm";
import { ChainViz, VIZ } from "./ServiceViz";
import { STEP_VIZ } from "./ApproachViz";
import { translations } from "./translations";

// Accueil : le film au défilement porte l'introduction, puis les sections de
// l'ancien site, sans la partie création : ce que je fais (chaîne animée et
// cartes animées), comment se passe une mission, la stack technique, le contact.

const EASE = [0.22, 1, 0.36, 1];

function Reveal({ children, className, delay = 0, as = "div", id }) {
  const Tag = motion[as] || motion.div;
  return (
    <Tag
      id={id}
      className={className}
      initial={{ opacity: 0, y: 16 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "-8% 0px" }}
      transition={{ duration: 0.6, ease: EASE, delay }}
    >
      {children}
    </Tag>
  );
}

function SectionHead({ label, title, lead, id }) {
  return (
    <Reveal className="section-head">
      <p className="section-label" id={id}>{label}</p>
      <h2 className="display display-lg">{title}</h2>
      {lead && <p className="lead">{lead}</p>}
    </Reveal>
  );
}

function Hero({ t }) {
  return (
    <div className="hero-film container">
      <div className="hero-film-copy">
        <p className="section-label">{t.hero.kicker}</p>
        <h1 className="display display-xl hero-film-title">{t.hero.title}</h1>
        <p className="lead hero-film-sub">{t.hero.subtitle}</p>
        <div className="hero-film-actions">
          <a href="#contact" className="btn btn-primary btn-lg">
            {t.hero.ctaPrimary}
            <ArrowRight size={18} aria-hidden="true" />
          </a>
          <a href="#services" className="btn btn-secondary btn-lg">{t.hero.ctaSecondary}</a>
        </div>
        <p className="hero-film-meta">{t.hero.meta}</p>
      </div>
      <p className="hero-film-scroll" aria-hidden="true">
        <span className="hero-film-wheel" />
        {t.hero.scroll}
      </p>
    </div>
  );
}

function Services({ t }) {
  const [linked, setLinked] = useState(null);
  const services = t.services.items.filter((s) => s.key !== "mobile" && s.key !== "content");
  return (
    <section id="services" className="section" aria-labelledby="services-label">
      <div className="container">
        <SectionHead id="services-label" label={t.nav.services} title={t.services.title} lead={t.services.lead} />
        <Reveal>
          <ChainViz t={t} linked={linked} setLinked={setLinked} />
        </Reveal>
        <div className="bento">
          {services.map((s, i) => {
            const Viz = VIZ[s.key];
            return (
              <Reveal
                key={s.key}
                id={`service-${s.key}`}
                as="article"
                className={`card card-${s.key}${linked === s.key ? " is-linked" : ""}`}
                delay={(i % 3) * 0.06}
              >
                <div onMouseEnter={() => setLinked(s.key)} onMouseLeave={() => setLinked(null)} className="card-hit">
                  {Viz && <div className="card-viz"><Viz L={t.viz} /></div>}
                  <div className="card-body">
                    <h3 className="card-title">{s.title}</h3>
                    <p>{s.desc}</p>
                    {s.deliverables && (
                      <div className="deliverables">
                        <span className="deliverables-label">{t.approach.deliverablesLabel}</span>
                        <ul>
                          {s.deliverables.map((d) => (
                            <li key={d}><Check size={14} strokeWidth={2.25} aria-hidden="true" />{d}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                    {s.tag && <span className="tag">{s.tag}</span>}
                  </div>
                </div>
              </Reveal>
            );
          })}
        </div>
      </div>
    </section>
  );
}

function Approach({ t }) {
  return (
    <section id="approche" className="section section-rule" aria-labelledby="approche-label">
      <div className="container">
        <SectionHead id="approche-label" label={t.nav.approach} title={t.approach.title} lead={t.approach.lead} />
        <ol className="mission">
          {t.approach.steps.map((st, i) => {
            const Viz = STEP_VIZ[i];
            return (
              <Reveal as="li" key={st.title} className="card mission-step" delay={i * 0.08}>
                <div className="card-hit">
                  <div className="mission-viz">
                    {i > 0 && <span className="mission-link" aria-hidden="true"><i /></span>}
                    <div className="card-viz">{Viz && <Viz L={t.approach.viz} />}</div>
                  </div>
                  <div className="card-body">
                    <h3 className="card-title">{st.title}</h3>
                    <p>{st.desc}</p>
                  </div>
                </div>
              </Reveal>
            );
          })}
        </ol>
      </div>
    </section>
  );
}

function Stack({ t }) {
  return (
    <section id="stack" className="section section-rule" aria-labelledby="stack-label">
      <div className="container">
        <SectionHead id="stack-label" label={t.nav.stack} title={t.stack.title} lead={t.stack.lead} />
        <div className="stack">
          {t.stack.groups.map((g, gi) => (
            <Reveal key={g.title} className="stack-group" delay={gi * 0.05}>
              <h3 className="stack-title">{g.title}</h3>
              <ul className="tiles">
                {g.items.map((item) => (
                  <li className="tile" key={item.name}>
                    <span className="tile-name mono">{item.name}</span>
                    <span className="tile-desc">{item.desc}</span>
                  </li>
                ))}
              </ul>
            </Reveal>
          ))}
        </div>
      </div>
    </section>
  );
}

function Contact({ t }) {
  const c = t.contact;
  return (
    <section id="contact" className="section section-rule" aria-labelledby="contact-label">
      <div className="container contact-grid">
        <Reveal className="contact-copy">
          <p className="section-label" id="contact-label">{c.label}</p>
          <h2 className="display display-xl">{c.title}</h2>
          <p className="lead">{c.subtitle}</p>
        </Reveal>
        <Reveal className="contact-panel" delay={0.1}>
          <div className="contact-actions">
            <a href={`mailto:${t.email}`} className="btn btn-primary btn-lg">
              <Mail size={18} aria-hidden="true" />
              {c.email}
            </a>
            <a href={t.linkedin} className="btn btn-secondary btn-lg" target="_blank" rel="noopener noreferrer">
              <Linkedin size={18} aria-hidden="true" />
              {c.linkedin}
            </a>
          </div>
          <p className="contact-mail mono">{t.email}</p>
          <p className="contact-note">{c.note}</p>
        </Reveal>
      </div>
    </section>
  );
}

export default function HomePage() {
  const [lang, setLang] = useState("fr");
  const t = translations[lang];

  useEffect(() => { document.documentElement.lang = lang; }, [lang]);
  const toggleLang = () => setLang((l) => (l === "fr" ? "en" : "fr"));

  const navItems = [
    { href: "#services", label: t.nav.services },
    { href: "#approche", label: t.nav.approach },
    { href: "#stack", label: t.nav.stack },
    { href: "/guides", label: t.nav.guides },
  ];

  return (
    <MotionConfig reducedMotion="user">
      <SiteNav t={t} lang={lang} onToggleLang={toggleLang} items={navItems} />
      <main>
        <ScrollFilm film={t.film} hero={<Hero t={t} />} />
        <Services t={t} />
        <Approach t={t} />
        <Stack t={t} />
        <Contact t={t} />
      </main>
      <SiteFooter t={t} items={navItems} />
    </MotionConfig>
  );
}
