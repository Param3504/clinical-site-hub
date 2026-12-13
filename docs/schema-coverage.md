# Schema coverage

`schema/clinic.schema.json` describes everything a client site can hold. The dashboard form and the site template adopt it step by step. This table tracks progress.

| Area | Fields | Rendered on site | In dashboard form |
| --- | --- | --- | --- |
| Brand | name, tagline, about, logo, favicon, primary colour | yes | yes |
| Contact | emergency number, email, phone, top bar text | yes | yes, plus support hours |
| Hospital basics | name, kind, tagline, about, year, beds, accent, address, phone, email, emergency | yes | yes |
| Timings | weekly hours, extra lines, holidays | weekly and extra lines, and a holiday notice when holidays exist | weekly and extra lines |
| Departments and facilities | lists | yes | yes |
| Photos | gallery, first image as banner | yes | yes |
| Doctors | name, role, qualifications, experience, photo | yes | yes |
| Services and stats | services, optional stats | yes | yes |
| Booking | labels and messages | yes | later |
| SEO | title, description, language | yes | later |
| Hero | custom title, text, image, buttons | yes | later |
| Social links, head office | contact.social and others | no | later |
| Support hours | contact.supportHours | no | yes |
| Testimonials, FAQs | network and per hospital | no | later |
| Health packages, insurance, accreditations | per hospital | no | later |
| Department details, doctor availability and fees | per hospital | no | later |
| Parking, transport, accessibility, visitor policy | per hospital | no | later |
| Domain, analytics, legal, audit | network | partly (legal text) | later |
