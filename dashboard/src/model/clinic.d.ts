/* Generated from schema/clinic.schema.json by scripts/gen-types.mjs. Do not edit by hand. */

export type Slug = string;
export type Color = string;
export type Phone = string;
export type Email = string;
export type Url = string;
export type Weekday = "mon" | "tue" | "wed" | "thu" | "fri" | "sat" | "sun";
export type Time = string;

/**
 * Everything needed to generate and run a clinic or hospital network website. One document per client.
 */
export interface Clinic {
  schemaVersion: "1.0";
  slug: Slug;
  status?: "draft" | "ready" | "published" | "archived";
  brand: Brand;
  contact: NetworkContact;
  hero?: Hero;
  navigation?: Navigation;
  /**
   * Headline numbers. Leave empty to derive them from the hospitals.
   */
  stats?: Stat[];
  services?: Service[];
  hospitals: Hospital[];
  booking?: Booking;
  testimonials?: Testimonial[];
  faqs?: Faq[];
  features?: Features;
  seo?: Seo;
  legal?: Legal;
  domain?: Domain;
  analytics?: Analytics;
  audit?: Audit;
}
export interface Brand {
  name: string;
  legalName?: string;
  tagline: string;
  about: string;
  foundedYear?: number;
  logo?: Image;
  logoOnDark?: Image;
  favicon?: Image;
  colors?: {
    primary?: Color;
    primarySoft?: Color;
  };
  typography?: {
    headingFont?: string;
    bodyFont?: string;
  };
}
/**
 * A file path, URL or data URL.
 */
export interface Image {
  src: string;
  alt?: string;
  caption?: string;
  width?: number;
  height?: number;
}
export interface NetworkContact {
  emergencyNumber: Phone;
  phone?: Phone;
  email: Email;
  whatsapp?: Phone;
  topbarText?: string;
  supportHours?: string;
  headOffice?: Address;
  social?: Social;
}
export interface Address {
  line1: string;
  line2?: string;
  landmark?: string;
  city: string;
  state?: string;
  pincode?: string;
  country?: string;
  mapUrl?: Url;
  latitude?: number;
  longitude?: number;
}
export interface Social {
  facebook?: Url;
  instagram?: Url;
  x?: Url;
  linkedin?: Url;
  youtube?: Url;
  whatsapp?: Url;
}
export interface Hero {
  eyebrow?: string;
  title?: string;
  text?: string;
  image?: Image;
  primaryCta?: Cta;
  secondaryCta?: Cta;
}
export interface Cta {
  label: string;
  target: string;
}
export interface Navigation {
  cta?: Cta;
  labels?: {
    home?: string;
    services?: string;
    hospitals?: string;
    contact?: string;
  };
}
export interface Stat {
  value: string;
  label: string;
}
export interface Service {
  id?: string;
  title: string;
  text: string;
  icon?: "heart" | "bone" | "baby" | "flask" | "brain" | "pulse" | "phone" | "cal";
  image?: Image;
}
export interface Hospital {
  id: Slug;
  name: string;
  kind: string;
  tagline: string;
  about: string;
  establishedYear?: number;
  beds?: number;
  accent?: Color;
  address: Address;
  contact: HospitalContact;
  emergency?: Emergency;
  timings: Timings;
  departments: string[];
  departmentDetails?: DepartmentDetail[];
  facilities?: string[];
  accreditations?: Accreditation[];
  insurance?: InsurancePartner[];
  languagesSpoken?: string[];
  /**
   * The first image is used as the hospital banner.
   */
  gallery: Image[];
  videoTourUrl?: Url;
  doctors?: Doctor[];
  packages?: HealthPackage[];
  testimonials?: Testimonial[];
  faqs?: Faq[];
  parking?: {
    available?: boolean;
    details?: string;
  };
  transport?: {
    nearestStation?: string;
    nearestBusStop?: string;
    details?: string;
  };
  accessibility?: string[];
  visitorPolicy?: string;
  seo?: Seo;
  status?: "draft" | "active" | "closed";
}
export interface HospitalContact {
  phone: Phone;
  appointmentPhone?: Phone;
  whatsapp?: Phone;
  email?: Email;
  website?: Url;
}
export interface Emergency {
  available?: boolean;
  number?: Phone;
  ambulanceNumber?: Phone;
  traumaLevel?: string;
}
export interface Timings {
  weeklyLabel?: string;
  weekly: DayTiming[];
  /**
   * Free lines such as visiting hours.
   */
  extra?: LabelValue[];
  holidays?: Holiday[];
  timezone?: string;
  notes?: string;
}
export interface DayTiming {
  day: Weekday;
  mode: "closed" | "open24" | "hours";
  slots?: Slot[];
}
export interface Slot {
  open: Time;
  close: Time;
}
export interface LabelValue {
  label: string;
  value: string;
}
export interface Holiday {
  date: string;
  label: string;
  mode: "closed" | "open24" | "hours";
  slots?: Slot[];
}
export interface DepartmentDetail {
  name: string;
  description?: string;
  headDoctorId?: string;
  image?: Image;
  opdTimings?: Timings;
}
export interface Accreditation {
  name: string;
  issuer?: string;
  year?: number;
  logo?: Image;
}
export interface InsurancePartner {
  name: string;
  cashless?: boolean;
  logo?: Image;
}
export interface Doctor {
  id?: string;
  name: string;
  role: string;
  department?: string;
  qualifications?: string;
  experienceYears?: number;
  languages?: string[];
  registrationNumber?: string;
  bio?: string;
  photo?: Image;
  consultationFee?: number;
  availability?: {
    mode?: "appointment" | "walk-in" | "both";
    days?: Weekday[];
    slots?: Slot[];
  };
}
export interface HealthPackage {
  name: string;
  description?: string;
  price?: number;
  currency?: string;
  includes?: string[];
}
export interface Testimonial {
  name: string;
  text: string;
  rating?: number;
  hospitalId?: string;
  photo?: Image;
}
export interface Faq {
  question: string;
  answer: string;
  hospitalId?: string;
}
export interface Seo {
  title?: string;
  description?: string;
  keywords?: string[];
  ogImage?: Image;
  canonicalUrl?: Url;
  language?: string;
}
export interface Booking {
  enabled?: boolean;
  eyebrow?: string;
  title?: string;
  text?: string;
  submitLabel?: string;
  successMessage?: string;
  errorMessage?: string;
  notifyEmail?: Email;
  advanceBookingDays?: number;
}
/**
 * Section switches. Omitted means on.
 */
export interface Features {
  topbar?: boolean;
  stats?: boolean;
  services?: boolean;
  testimonials?: boolean;
  faqs?: boolean;
  booking?: boolean;
  gallery?: boolean;
  doctors?: boolean;
}
export interface Legal {
  disclaimer?: string;
  copyright?: string;
  privacyPolicyUrl?: Url;
  termsUrl?: Url;
  registrationNumber?: string;
}
export interface Domain {
  subdomain?: string;
  customDomain?: string;
  verified?: boolean;
}
export interface Analytics {
  googleAnalyticsId?: string;
  metaPixelId?: string;
}
export interface Audit {
  createdAt?: string;
  updatedAt?: string;
  createdBy?: string;
  notes?: string;
}
