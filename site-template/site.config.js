window.SITE_CONFIG = {
  meta: {
    title: "Meridian Care Network",
    description: "Hospitals and clinics delivering round-the-clock care."
  },
  theme: {
    accent: "#0f766e",
    accentSoft: "#ccfbf1"
  },
  sections: [
    {
      type: "topbar",
      props: {
        left: "Trusted care, close to home",
        emergencyLabel: "Emergency",
        emergencyNumber: "+91 80 4000 0000"
      }
    },
    {
      type: "navbar",
      props: {
        brand: "Meridian Care Network",
        cta: { label: "Book a visit", target: "contact" }
      }
    },
    {
      type: "hero",
      id: "home",
      nav: "Home",
      props: {
        eyebrow: "Hospitals and clinics",
        title: "Trusted care, close to home",
        text: "Meridian Care Network is a group of hospitals and clinics delivering round-the-clock emergency, surgical and specialty care. Every site follows the same clinical standards, with teams that know their communities.",
        primary: { label: "Find a hospital", target: "hospitals" },
        secondary: { label: "Book a visit", target: "contact" },
        image: { src: "images/h1-1-exterior.svg", alt: "Hospital building" }
      }
    },
    {
      type: "stats",
      props: {
        items: [
          { value: "2", label: "Hospitals" },
          { value: "450+", label: "Beds" },
          { value: "120+", label: "Specialists" },
          { value: "24/7", label: "Emergency care" }
        ]
      }
    },
    {
      type: "services",
      id: "services",
      nav: "Services",
      props: {
        eyebrow: "What we treat",
        title: "Care across every stage of life",
        items: [
          { icon: "heart", title: "Cardiology", text: "Diagnostics, interventions and long-term heart care." },
          { icon: "bone", title: "Orthopaedics", text: "Joint replacement, sports injury and trauma care." },
          { icon: "baby", title: "Maternity & Paediatrics", text: "Antenatal care, delivery and child health." },
          { icon: "flask", title: "Diagnostics & Lab", text: "Imaging and pathology with fast reporting." },
          { icon: "brain", title: "Neurosciences", text: "Stroke, epilepsy and spine programmes." },
          { icon: "pulse", title: "Emergency & Critical Care", text: "Trauma-ready teams and ICU, always on." }
        ]
      }
    },
    {
      type: "hospitalCards",
      id: "hospitals",
      nav: "Our hospitals",
      props: {
        eyebrow: "Our network",
        title: "Choose your hospital"
      }
    },
    {
      type: "hospital",
      id: "city-general",
      props: {
        name: "City General Hospital",
        kind: "Multi-speciality hospital",
        tagline: "Complete multi-speciality care in the heart of the city",
        accent: "#0f766e",
        accentSoft: "#ccfbf1",
        banner: { src: "images/h1-1-exterior.svg", alt: "City General Hospital building" },
        actions: { bookLabel: "Book at this hospital", callLabel: "Call emergency", callNumber: "+91 80 4000 1199" },
        facts: [
          { label: "Beds", value: "300" },
          { label: "Established", value: "1998" },
          { label: "Departments", value: "6" },
          { label: "Emergency", value: "+91 80 4000 1199" }
        ],
        about: {
          eyebrow: "About",
          title: "About the hospital",
          text: "City General Hospital is our flagship 300-bed facility with a Level 1 trauma centre, advanced cardiac and neuro units, and modern operating theatres."
        },
        hours: {
          title: "Opening hours",
          items: [
            { label: "Emergency", value: "24 hours, every day" },
            { label: "Outpatient (OPD)", value: "Mon – Sat, 8:00 am – 8:00 pm" },
            { label: "Visiting hours", value: "Daily, 4:00 pm – 7:00 pm" }
          ]
        },
        departments: { title: "Departments", items: ["Cardiology", "Neurology", "Orthopaedics", "General Surgery", "Emergency Medicine", "Radiology"] },
        facilities: { title: "Facilities", items: ["Level 1 trauma centre", "24/7 pharmacy", "Cath lab", "MRI and CT", "ICU and NICU", "Ambulance service"] },
        gallery: {
          eyebrow: "Photos",
          title: "Take a look inside",
          items: [
            { src: "images/h1-1-exterior.svg", alt: "Main building", caption: "Main building" },
            { src: "images/h1-2-reception.svg", alt: "Reception and admissions", caption: "Reception and admissions" },
            { src: "images/h1-3-ward.svg", alt: "Private patient room", caption: "Private patient room" },
            { src: "images/h1-4-theatre.svg", alt: "Operating theatre", caption: "Operating theatre" },
            { src: "images/h1-5-lab.svg", alt: "Diagnostics laboratory", caption: "Diagnostics laboratory" },
            { src: "images/h1-6-garden.svg", alt: "Healing garden", caption: "Healing garden" }
          ]
        },
        team: {
          eyebrow: "Our team",
          title: "Meet our doctors",
          items: [
            { name: "Dr. Anita Rao", role: "Senior Cardiologist", detail: "MD, DM Cardiology · 18 yrs" },
            { name: "Dr. Vikram Shetty", role: "Orthopaedic Surgeon", detail: "MS Ortho · 14 yrs" },
            { name: "Dr. Meera Nair", role: "Neurologist", detail: "MD, DM Neurology · 12 yrs" },
            { name: "Dr. Imran Khan", role: "Emergency Physician", detail: "MD Emergency Medicine · 10 yrs" }
          ]
        },
        contact: {
          title: "Visit and contact",
          address: "12 Residency Road, Bengaluru, Karnataka 560025",
          phone: "+91 80 4000 1111",
          email: "city@meridiancare.example",
          mapNote: "Map placeholder. Embed this hospital's map here."
        }
      }
    },
    {
      type: "hospital",
      id: "lakeside-womens",
      props: {
        name: "Lakeside Women & Child Hospital",
        kind: "Speciality hospital",
        tagline: "Gentle, expert care for mothers and children",
        accent: "#1d4ed8",
        accentSoft: "#dbeafe",
        banner: { src: "images/h2-1-exterior.svg", alt: "Lakeside hospital entrance" },
        actions: { bookLabel: "Book at this hospital", callLabel: "Call emergency", callNumber: "+91 80 4000 2299" },
        facts: [
          { label: "Beds", value: "150" },
          { label: "Established", value: "2009" },
          { label: "Departments", value: "6" },
          { label: "Emergency", value: "+91 80 4000 2299" }
        ],
        about: {
          eyebrow: "About",
          title: "About the hospital",
          text: "Lakeside is a 150-bed speciality hospital focused on maternity, neonatal and paediatric care, with family-friendly suites and a dedicated child development centre."
        },
        hours: {
          title: "Opening hours",
          items: [
            { label: "Labour and emergency", value: "24 hours, every day" },
            { label: "Outpatient (OPD)", value: "Mon – Sat, 9:00 am – 6:00 pm" },
            { label: "Visiting hours", value: "Daily, 5:00 pm – 7:30 pm" }
          ]
        },
        departments: { title: "Departments", items: ["Obstetrics", "Gynaecology", "Neonatology", "Paediatrics", "Fertility", "Child Development"] },
        facilities: { title: "Facilities", items: ["Level 3 NICU", "Birthing suites", "Lactation support", "Vaccination clinic", "24/7 pharmacy", "Ambulance service"] },
        gallery: {
          eyebrow: "Photos",
          title: "Take a look inside",
          items: [
            { src: "images/h2-1-exterior.svg", alt: "Hospital entrance", caption: "Hospital entrance" },
            { src: "images/h2-2-consult.svg", alt: "Consultation wing", caption: "Consultation wing" },
            { src: "images/h2-3-ward.svg", alt: "Maternity suite", caption: "Maternity suite" },
            { src: "images/h2-4-reception.svg", alt: "Family lounge", caption: "Family lounge" },
            { src: "images/h2-5-garden.svg", alt: "Children's play garden", caption: "Children's play garden" },
            { src: "images/h2-6-lab.svg", alt: "Paediatric lab", caption: "Paediatric lab" }
          ]
        },
        team: {
          eyebrow: "Our team",
          title: "Meet our doctors",
          items: [
            { name: "Dr. Kavya Menon", role: "Obstetrician", detail: "MS OBG · 16 yrs" },
            { name: "Dr. Suresh Pillai", role: "Neonatologist", detail: "MD, DM Neonatology · 13 yrs" },
            { name: "Dr. Farah Siddiqui", role: "Paediatrician", detail: "MD Paediatrics · 11 yrs" }
          ]
        },
        contact: {
          title: "Visit and contact",
          address: "45 Lake View Avenue, Bengaluru, Karnataka 560037",
          phone: "+91 80 4000 2222",
          email: "lakeside@meridiancare.example",
          mapNote: "Map placeholder. Embed this hospital's map here."
        }
      }
    },
    {
      type: "booking",
      id: "contact",
      nav: "Contact",
      props: {
        eyebrow: "Get in touch",
        title: "Book a visit or ask us anything",
        text: "Tell us which hospital you prefer and we will call to confirm your slot.",
        email: "hello@meridiancare.example",
        phone: "+91 80 4000 0000",
        submitLabel: "Request appointment",
        successMessage: "Thanks. This is a demo form, so nothing was sent.",
        errorMessage: "Please enter your name and phone number."
      }
    },
    {
      type: "footer",
      props: {
        about: "Meridian Care Network is a group of hospitals and clinics delivering round-the-clock emergency, surgical and specialty care.",
        note: "Sample template with placeholder content. Not a real medical provider. In an emergency call your local emergency number."
      }
    }
  ]
};
