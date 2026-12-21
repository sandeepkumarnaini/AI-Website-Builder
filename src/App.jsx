import { useState } from 'react';
import { ArrowDown, ArrowRight, ArrowUpRight, Menu, X } from 'lucide-react';
import site from './content/site.json';

function Header() {
  const [menuOpen, setMenuOpen] = useState(false);
  const closeMenu = () => setMenuOpen(false);

  return (
    <header className="site-header">
      <a className="wordmark" href="#top" onClick={closeMenu} aria-label="Form and Field home">
        <span className="wordmark-mark" aria-hidden="true">f<span>·</span>f</span>
        <span className="wordmark-name">FORM <i>&</i> FIELD</span>
      </a>
      <button className="menu-toggle" type="button" onClick={() => setMenuOpen(!menuOpen)} aria-label={menuOpen ? 'Close navigation' : 'Open navigation'} aria-expanded={menuOpen}>
        {menuOpen ? <X size={22} /> : <Menu size={22} />}
      </button>
      <nav className={`main-nav${menuOpen ? ' is-open' : ''}`} aria-label="Main navigation">
        <a href="#studio" onClick={closeMenu}>Studio</a>
        <a href="#services" onClick={closeMenu}>What we do</a>
        <a href="#work" onClick={closeMenu}>Our work</a>
        <a className="nav-contact" href="#contact" onClick={closeMenu}>Let's talk <ArrowUpRight size={15} /></a>
      </nav>
    </header>
  );
}

function Hero() {
  return (
    <section className="hero" id="top">
      <div className="hero-copy">
        <p className="eyebrow"><span className="eyebrow-dot" />{site.hero.eyebrow}</p>
        <h1>{site.hero.title} <em>{site.hero.highlight}</em></h1>
        <p className="hero-description">{site.hero.description}</p>
        <div className="hero-actions">
          <a className="button button-dark" href="#work">{site.hero.primaryCta}<ArrowUpRight size={17} /></a>
          <a className="text-link" href="#studio">{site.hero.secondaryCta}<ArrowRight size={15} /></a>
        </div>
        <a className="hero-scroll" href="#studio"><ArrowDown size={15} /> Scroll to explore</a>
      </div>
      <div className="hero-visual">
        <img src={site.hero.image} alt={site.hero.imageAlt} />
        <div className="hero-note"><span className="note-star">✳</span><span>Made for the way<br />you live now.</span></div>
        <div className="hero-image-caption"><span>01 / 04</span><span>A home in its own rhythm</span></div>
      </div>
      <div className="hero-index" aria-hidden="true">F&F — 01</div>
    </section>
  );
}

function SectionHeading({ section, light = false, centered = false }) {
  return (
    <div className={`section-heading${light ? ' is-light' : ''}${centered ? ' is-centered' : ''}`}>
      <p className="eyebrow"><span className="eyebrow-line" />{section.eyebrow}</p>
      <h2>{section.title}</h2>
      {section.intro && <p className="section-intro">{section.intro}</p>}
    </div>
  );
}

function IntroSection({ section }) {
  return (
    <section className="intro-section section-pad" id={section.id}>
      <div className="intro-topline"><span>01 — THE STUDIO</span><span>DESIGN WITH FEELING</span></div>
      <div className="intro-layout">
        <div className="intro-title"><p className="eyebrow"><span className="eyebrow-line" />{section.eyebrow}</p><h2>{section.title}</h2></div>
        <div className="intro-details"><p>{section.intro}</p><a className="text-link" href="#contact">A little more about us <ArrowRight size={15} /></a></div>
      </div>
      <div className="stat-row">
        {section.items?.map((item, index) => <div className="stat" key={`${item.title}-${index}`}><strong>{item.title}</strong><span>{item.body}</span></div>)}
      </div>
    </section>
  );
}

function ServicesSection({ section }) {
  return (
    <section className="services-section section-pad" id={section.id}>
      <div className="services-top"><SectionHeading section={section} /><span className="section-number">02 / WHAT WE DO</span></div>
      <div className="service-grid">
        {section.items?.map((item, index) => (
          <article className="service-card" key={`${item.title}-${index}`}>
            <div className="service-card-top"><span className="service-index">{String(index + 1).padStart(2, '0')}</span><ArrowUpRight size={18} /></div>
            <div><p className="service-meta">{item.meta}</p><h3>{item.title}</h3><p className="service-body">{item.body}</p></div>
          </article>
        ))}
      </div>
    </section>
  );
}

function ProjectsSection({ section }) {
  return (
    <section className="work-section section-pad" id={section.id}>
      <div className="work-heading"><SectionHeading section={section} /><a className="text-link" href="#contact">Have a project in mind? <ArrowRight size={15} /></a></div>
      <div className="project-grid">
        {section.items?.map((item, index) => (
          <article className={`project-card project-card-${index + 1}`} key={`${item.title}-${index}`}>
            <div className="project-image"><img src={item.image} alt={item.alt || item.title} loading="lazy" /><span className="project-arrow"><ArrowUpRight size={19} /></span></div>
            <div className="project-caption"><div><h3>{item.title}</h3><p>{item.body}</p></div><span>{item.meta}</span></div>
          </article>
        ))}
      </div>
    </section>
  );
}

function ProcessSection({ section }) {
  return (
    <section className="process-section section-pad" id={section.id}>
      <div className="process-heading"><SectionHeading section={section} /><span className="process-mark" aria-hidden="true">F<span>&</span>F</span></div>
      <div className="process-grid">
        {section.items?.map((item, index) => <article className="process-step" key={`${item.title}-${index}`}><span className="process-count">0{index + 1}</span><div><h3>{item.title}</h3><p>{item.body}</p></div></article>)}
      </div>
    </section>
  );
}

function TestimonialsSection({ section }) {
  return (
    <section className="testimonials-section section-pad" id={section.id}>
      <div className="testimonials-heading"><SectionHeading section={section} light /><span className="quote-mark" aria-hidden="true">“</span></div>
      <div className="testimonial-grid">
        {section.items?.map((item, index) => <figure className="testimonial-card" key={`${item.name || 'client'}-${index}`}><blockquote>“{item.quote || item.body}”</blockquote><figcaption><span className="client-avatar">{(item.name || 'F').split(' ').map(part => part[0]).join('').slice(0, 2)}</span><span><strong>{item.name}</strong><small>{item.role}</small></span></figcaption></figure>)}
      </div>
    </section>
  );
}

function FaqSection({ section }) {
  return (
    <section className="faq-section section-pad" id={section.id}>
      <SectionHeading section={section} />
      <div className="faq-list">{section.items?.map((item, index) => <details className="faq-item" key={`${item.title}-${index}`}><summary><span>{item.title}</span><span className="faq-plus">+</span></summary><p>{item.body}</p></details>)}</div>
    </section>
  );
}

function GenericSection({ section }) {
  return (
    <section className="generic-section section-pad" id={section.id}>
      <SectionHeading section={section} centered />
      <div className="generic-grid">{section.items?.map((item, index) => <article className="generic-card" key={`${item.title}-${index}`}><span className="service-index">{String(index + 1).padStart(2, '0')}</span><h3>{item.title}</h3><p>{item.body || item.quote}</p></article>)}</div>
    </section>
  );
}

function DynamicSection({ section }) {
  if (section.type === 'intro') return <IntroSection section={section} />;
  if (section.type === 'services') return <ServicesSection section={section} />;
  if (section.type === 'projects') return <ProjectsSection section={section} />;
  if (section.type === 'process') return <ProcessSection section={section} />;
  if (section.type === 'testimonials') return <TestimonialsSection section={section} />;
  if (section.type === 'faq') return <FaqSection section={section} />;
  return <GenericSection section={section} />;
}

function ContactSection() {
  return (
    <section className="contact-section section-pad" id="contact">
      <div className="contact-kicker"><span className="eyebrow-line" />{site.contact.eyebrow}<span>LET'S MAKE A PLACE</span></div>
      <div className="contact-layout"><h2>{site.contact.title}</h2><div className="contact-copy"><p>{site.contact.description}</p><a className="button button-paper" href={`mailto:${site.contact.email}`}>Start a conversation <ArrowUpRight size={17} /></a></div></div>
      <div className="contact-bottom"><span>Brooklyn, New York · Working everywhere</span><a href={`mailto:${site.contact.email}`}>{site.contact.email}</a></div>
    </section>
  );
}

export default function App() {
  return (
    <>
      <Header />
      <main>
        <Hero />
        {site.sections.map(section => <DynamicSection key={section.id} section={section} />)}
        <ContactSection />
      </main>
      <footer className="site-footer"><a className="footer-wordmark" href="#top">FORM <i>&</i> FIELD<span>®</span></a><span>Spaces for living, made with care.</span><a href="#top">Back to the top ↑</a><span>© 2026 Form & Field Studio</span></footer>
    </>
  );
}
