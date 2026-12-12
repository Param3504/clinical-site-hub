import { timingItems } from "./timings.mjs";

const DEFAULT_ICONS = ["heart", "pulse", "flask", "brain", "baby", "bone"];

function clamp(n) {
  return Math.max(0, Math.min(255, Math.round(n)));
}

export function softFrom(hex, amount = 0.86) {
  const value = /^#[0-9a-fA-F]{6}$/.test(hex) ? hex : "#0f766e";
  const r = parseInt(value.slice(1, 3), 16);
  const g = parseInt(value.slice(3, 5), 16);
  const b = parseInt(value.slice(5, 7), 16);
  const mix = (c) => clamp(c + (255 - c) * amount);
  return "#" + [mix(r), mix(g), mix(b)].map((c) => c.toString(16).padStart(2, "0")).join("");
}

export function formatAddress(a) {
  if (!a) return "";
  const cityLine = [[a.city, a.state].filter(Boolean).join(", "), a.pincode].filter(Boolean).join(" ");
  return [a.line1, a.line2, a.landmark, cityLine].filter(Boolean).join(", ");
}

function image(img, fallbackAlt) {
  if (!img || !img.src) return undefined;
  return { src: img.src, alt: img.alt || fallbackAlt || "" };
}

function hospitalSection(h, clinic, primary) {
  const accent = h.accent || primary;
  const emergencyNumber = (h.emergency && h.emergency.number) || clinic.contact.emergencyNumber;
  const emergencyAvailable = !!(h.emergency && h.emergency.available);
  const facts = [];
  if (h.beds) facts.push({ label: "Beds", value: String(h.beds) });
  if (h.establishedYear) facts.push({ label: "Established", value: String(h.establishedYear) });
  facts.push({ label: "Departments", value: String((h.departments || []).length) });
  if (emergencyNumber) facts.push({ label: "Emergency", value: emergencyNumber });
  const gallery = h.gallery || [];
  return {
    type: "hospital",
    id: h.id,
    props: {
      name: h.name,
      kind: h.kind,
      tagline: h.tagline,
      accent,
      accentSoft: softFrom(accent),
      banner: image(gallery[0], h.name),
      actions: {
        bookLabel: "Book at this hospital",
        callLabel: emergencyNumber ? "Call emergency" : "",
        callNumber: emergencyNumber || ""
      },
      facts,
      about: { eyebrow: "About", title: "About the hospital", text: h.about },
      hours: { title: "Opening hours", items: timingItems(h.timings, { emergencyAvailable }) },
      departments: { title: "Departments", items: h.departments || [] },
      facilities: { title: "Facilities", items: h.facilities || [] },
      gallery: {
        eyebrow: "Photos",
        title: "Take a look inside",
        items: gallery.map((g, i) => ({
          src: g.src,
          alt: g.alt || `${h.name} photo ${i + 1}`,
          caption: g.caption || g.alt || ""
        }))
      },
      team: {
        eyebrow: "Our team",
        title: "Meet our doctors",
        items: (h.doctors || []).map((d) => ({
          name: d.name,
          role: d.role,
          detail: [d.qualifications, d.experienceYears ? `${d.experienceYears} yrs` : ""].filter(Boolean).join(" · "),
          photo: image(d.photo, d.name)
        }))
      },
      contact: {
        title: "Visit and contact",
        address: formatAddress(h.address),
        phone: h.contact.phone,
        email: h.contact.email || "",
        mapNote: "Map placeholder. Embed this hospital's map here.",
        mapUrl: h.address.mapUrl || ""
      }
    }
  };
}

function derivedStats(hospitals) {
  const beds = hospitals.reduce((sum, h) => sum + (h.beds || 0), 0);
  const doctors = hospitals.reduce((sum, h) => sum + (h.doctors || []).length, 0);
  const stats = [{ value: String(hospitals.length), label: hospitals.length === 1 ? "Hospital" : "Hospitals" }];
  if (beds) stats.push({ value: String(beds), label: "Beds" });
  if (doctors) stats.push({ value: String(doctors), label: "Doctors" });
  if (hospitals.some((h) => h.emergency && h.emergency.available)) stats.push({ value: "24/7", label: "Emergency care" });
  return stats;
}

export function toSiteConfig(clinic) {
  const brand = clinic.brand;
  const hospitals = clinic.hospitals || [];
  const features = clinic.features || {};
  const on = (key) => features[key] !== false;
  const labels = (clinic.navigation && clinic.navigation.labels) || {};
  const primary = (brand.colors && brand.colors.primary) || "#0f766e";
  const primarySoft = (brand.colors && brand.colors.primarySoft) || softFrom(primary);
  const hero = clinic.hero || {};
  const sections = [];

  if (on("topbar") && (clinic.contact.topbarText || clinic.contact.emergencyNumber)) {
    sections.push({
      type: "topbar",
      props: {
        left: clinic.contact.topbarText || brand.tagline,
        emergencyLabel: "Emergency",
        emergencyNumber: clinic.contact.emergencyNumber
      }
    });
  }

  sections.push({
    type: "navbar",
    props: {
      brand: brand.name,
      logo: image(brand.logo, brand.name),
      cta: (clinic.navigation && clinic.navigation.cta) || { label: "Book a visit", target: "contact" }
    }
  });

  const firstBanner = hospitals[0] && hospitals[0].gallery && hospitals[0].gallery[0];
  sections.push({
    type: "hero",
    id: "home",
    nav: labels.home || "Home",
    props: {
      eyebrow: hero.eyebrow || "Hospitals and clinics",
      title: hero.title || brand.tagline,
      text: hero.text || brand.about,
      primary: hero.primaryCta || {
        label: hospitals.length > 1 ? "Find a hospital" : "Explore",
        target: hospitals.length > 1 ? "hospitals" : (hospitals[0] && hospitals[0].id) || "contact"
      },
      secondary: hero.secondaryCta || { label: "Book a visit", target: "contact" },
      image: image(hero.image || firstBanner, brand.name)
    }
  });

  if (on("stats")) {
    const items = (clinic.stats && clinic.stats.length) ? clinic.stats : derivedStats(hospitals);
    sections.push({ type: "stats", props: { items } });
  }

  if (on("services") && (clinic.services || []).length) {
    sections.push({
      type: "services",
      id: "services",
      nav: labels.services || "Services",
      props: {
        eyebrow: "What we treat",
        title: "Care across every stage of life",
        items: clinic.services.map((s, i) => ({
          icon: s.icon || DEFAULT_ICONS[i % DEFAULT_ICONS.length],
          title: s.title,
          text: s.text
        }))
      }
    });
  }

  if (hospitals.length > 1) {
    sections.push({
      type: "hospitalCards",
      id: "hospitals",
      nav: labels.hospitals || "Our hospitals",
      props: { eyebrow: "Our network", title: "Choose your hospital" }
    });
  }

  hospitals.forEach((h) => sections.push(hospitalSection(h, clinic, primary)));

  const booking = clinic.booking || {};
  if (on("booking") && booking.enabled !== false) {
    sections.push({
      type: "booking",
      id: "contact",
      nav: labels.contact || "Contact",
      props: {
        eyebrow: booking.eyebrow || "Get in touch",
        title: booking.title || "Book a visit or ask us anything",
        text: booking.text || "Tell us which hospital you prefer and we will call to confirm your slot.",
        email: clinic.contact.email,
        phone: clinic.contact.emergencyNumber,
        submitLabel: booking.submitLabel || "Request appointment",
        successMessage: booking.successMessage || "Thanks. We will call you to confirm your appointment.",
        errorMessage: booking.errorMessage || "Please enter your name and phone number."
      }
    });
  }

  const legal = clinic.legal || {};
  sections.push({
    type: "footer",
    props: {
      logo: image(brand.logoOnDark || brand.logo, brand.name),
      about: brand.about,
      note: [legal.copyright, legal.disclaimer].filter(Boolean).join(" ") || "In an emergency call your local emergency number."
    }
  });

  const seo = clinic.seo || {};
  return {
    meta: {
      title: seo.title || brand.name,
      description: seo.description || brand.tagline,
      language: seo.language || "en",
      favicon: image(brand.favicon, brand.name)
    },
    theme: { accent: primary, accentSoft: primarySoft },
    sections
  };
}
