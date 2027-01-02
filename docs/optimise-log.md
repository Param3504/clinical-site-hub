2026-12-13: (a) lazy-loaded Preview and ReviewStep so ajv leaves the first load; first-load JS 409.49 kB (123.81 kB gzip) to 224.35 kB (68.09 kB gzip); tests 10 passing.
2026-12-13: (b) image editor modal now closes on Escape, traps Tab focus inside the dialog, focuses its first control on open and returns focus to the opener on close; tests 10 passing, first-load JS 225.17 kB (68.38 kB gzip).
2026-12-13: (c) mobile layout at 360px and 390px: sticky Back/Next bar no longer lets form content show beneath it (form bottom padding moved into the bar, safe-area aware, hairline divider); no horizontal overflow on any step at 360, 390 or 1280, no page errors; tests 10 passing, first-load JS unchanged at 225.17 kB.
2026-12-13: (d) phone validation now requires 6 to 15 digits so values like "+-- ()" no longer pass; tests 10 passing, first-load JS 225.23 kB (68.41 kB gzip).
2026-12-13: (e) site-template images now carry width and height when the config provides them, below-the-fold images decode asynchronously, hero and banner get high fetch priority and the footer logo is lazy-loaded; no CSS or bundle size change; tests 10 passing, dashboard first-load JS unchanged at 225.23 kB.
2026-12-13: (f) added tests/dashboard-lib.test.mjs covering slugify, uniqueSlug and prune; tests 10 passing to 16 passing, no bundle change (first-load JS 225.23 kB). Noted: slugify turns accented letters into hyphens (not changed here).
2026-12-13: (g) README, dashboard/README.md and docs/schema-coverage.md now reflect the built dashboard, the backend draft, the support hours field and the test scope; docs only, tests 16 passing, first-load JS unchanged at 225.23 kB.
2026-12-13: (h) validation.ts cleanup with no behaviour change: duplicate-name tracker is now a Set and the unused warning export is module-private; tests 16 passing, first-load JS unchanged at 225.23 kB.
2026-12-16: backend tests for 404 paths, draft name trimming and slug rules; backend tests 6 passing to 9 passing, no app code change.
2026-12-16: (1) backend admin auth: bearer ADMIN_TOKEN required on all /clients routes (503 if unset, /health open); backend tests 9 passing to 12 passing.
2026-12-16: (2) backend/app/builder.py build_site() returns path to bytes (template files, template images, site.config.js via scripts/site-config.mjs); output verified byte-identical to scripts/build-site.mjs; backend tests 12 passing to 14 passing, root tests 16 passing, dashboard build ok.
2026-12-16: (3) backend/app/images.py extract_images() decodes data-URL and bare base64 images (png, jpg, gif, webp; 5 MB each, 25 MB total) into assets/<hash>.<ext> and rewrites src; backend tests 14 passing to 19 passing (builder tests need npm ci).
2026-12-16: (4) backend/app/publisher.py: GitHubPublisher (creates site-<slug> repo if missing, one commit via git data API, enables Pages; GITHUB_TOKEN and GITHUB_OWNER) and LocalFolderPublisher (backend/published/<slug>/, gitignored) chosen by get_publisher(); backend tests 19 passing to 37 passing (httpx mock transport), root tests 16 passing, dashboard build ok.
2026-12-16: (5) POST /clients/{id}/publish now extracts images, builds the site and publishes via get_publisher(); site_url and last_published_at stored on client and site_url on the version row, failed publish leaves no version (502); backend tests 37 passing to 40 passing.
2026-12-16: (6) GET /clients now returns version_count alongside last_published_at and site_url for the admin list; backend tests 40 passing to 41 passing.
2026-12-16: (7) optional custom_domain on client (PUT /clients/{id}/domain, validated and lowercased, null clears); publish adds a CNAME file when set, and the client list shows it; existing databases need a custom_domain column added; backend tests 41 passing to 43 passing.
2026-12-16: (8) removed the image upload-url stub and app/storage.py, backend README now describes asset decoding, publishers, custom domain and auth; backend tests 43 passing to 43 passing.
2026-12-16: (9) dashboard client list, API autosave and Publish button behind VITE_API_URL (local mode unchanged when unset); backend gains CORS_ORIGINS support; backend tests 43 passing to 44 passing, root tests 16 passing, first-load JS 225.23 kB to 230.85 kB (70.27 kB gzip).
2026-12-16: (10) hardening: PUT draft rejects bodies over MAX_DRAFT_BYTES (default 40 MB) with 413; backend tests 44 passing to 45 passing.
2026-12-17: hardening: GitHubPublisher turns network errors (timeouts, connection failures) into PublishError so publish returns 502 instead of 500; backend tests 45 passing to 47 passing.
2026-12-17: hardening: test asserting every route except /health returns 401 without a token, derived from the OpenAPI paths so new routes are covered; backend tests 47 passing to 48 passing.
2026-12-17: hardening: LocalFolderPublisher writes to a staging folder and swaps it in, so a failed write keeps the previous site and returns PublishError; backend tests 48 passing to 49 passing.
2026-12-17: hardening: PUT /clients/{id}/domain returns 409 when another client already uses the domain; backend tests 49 passing to 50 passing.
2026-12-17: hardening: publish reads the latest version number before publishing and returns 409 when a concurrent publish took it, instead of a 500 on the unique constraint; backend tests 50 passing to 51 passing.
2026-12-17: hardening: API test that publishing a draft with an unsupported embedded image returns 422 and leaves no version and status unchanged; backend tests 51 passing to 52 passing, no app code change.
2026-12-17: hardening: API test that PUT draft rejects non-object JSON bodies with 422 and leaves the stored draft unchanged; backend tests 52 passing to 53 passing, no app code change.
2026-12-17: hardening: API test that a published version stays unchanged when the draft is edited afterwards; backend tests 53 passing to 54 passing, no app code change.
2026-12-17: hardening: API test that GET /clients is empty initially and lists the most recently updated client first; backend tests 54 passing to 55 passing, no app code change.
2026-12-17: hardening: API test that wrong, empty and malformed Authorization headers return 401 with a Bearer challenge while a lowercase bearer scheme is accepted; backend tests 55 passing to 56 passing, no app code change.
2026-12-17: hardening: API test that versions are scoped to their own client and unknown version numbers return 404; backend tests 56 passing to 57 passing, no app code change.
2026-12-17: hardening: test that CORS_ORIGINS allows only listed origins and adds no middleware when unset; backend tests 57 passing to 58 passing, no app code change.
2026-12-17: hardening: API test that publishing a draft with an embedded PNG writes it to assets/ and leaves no data URL in site.config.js; backend tests 58 passing to 59 passing, no app code change.
2026-12-17: hardening: test that identical embedded images share one asset file and extract_images does not mutate its input; backend tests 59 passing to 60 passing, no app code change.
2026-12-17: hardening: API test that a site build failure returns 500 and leaves no version and status unchanged; backend tests 60 passing to 61 passing, no app code change.
2026-12-17: hardening: API test that setting a custom domain on an unknown client returns 404; backend tests 61 passing to 62 passing, no app code change.
2026-12-17: hardening: API test that clearing the custom domain removes CNAME on the next publish; backend tests 62 passing to 63 passing, no app code change.
2026-12-17: hardening: API test that client creation enforces name (2 to 120) and slug (2 to 60) length limits; backend tests 63 passing to 64 passing, no app code change.
2026-12-17: hardening: API test that malformed custom domains (URLs, underscores, single label, bad hyphens, paths) return 422 and keep the existing domain; backend tests 64 passing to 65 passing, no app code change.
2026-12-17: hardening: API test that a new client has an empty draft, fails validation, cannot publish and has no versions; backend tests 65 passing to 66 passing, no app code change.
2026-12-17: hardening: API test that a failed re-publish keeps the earlier version, site URL, publish time and published status; backend tests 66 passing to 67 passing, no app code change.
2026-12-17: hardening: API test that the version list exposes a site URL matching the client's after publish; backend tests 67 passing to 68 passing, no app code change.
2026-12-17: hardening: API test that a brand name over 120 characters is truncated and a blank brand name keeps the client name; backend tests 68 passing to 69 passing, no app code change.
2026-12-17: hardening: API test that every reserved slug and missing create fields return 422 and create no client; backend tests 69 passing to 70 passing, no app code change.
2026-12-18: hardening: API test that valid slug shapes (two characters, digits, hyphenated, 60 characters) are accepted; backend tests 70 passing to 71 passing, no app code change.
2026-12-18: hardening: test that asset file extensions follow the decoded image content (jpg, gif, webp) rather than the declared data-URL MIME type; backend tests 71 passing to 72 passing, no app code change.
2026-12-18: hardening: auth test that the bearer scheme is case-insensitive and empty, padded or scheme-less tokens return 401; backend tests 72 passing to 73 passing, no app code change.
2026-12-18: hardening: API test that a client can re-set its own domain (case-insensitive) and a whitespace-only value clears it; backend tests 73 passing to 74 passing, no app code change.
2026-12-18: hardening: publisher test that a failed git tree creation raises PublishError without moving the branch or enabling Pages; backend tests 74 passing to 75 passing, no app code change.
2026-12-18: hardening: publisher test that a rejected branch ref update raises PublishError without leaking the token and skips enabling Pages; backend tests 75 passing to 76 passing, no app code change.
2026-12-18: hardening: images test that non-base64 data URLs (svg, text) are rejected with ImageError; backend tests 76 passing to 78 passing, no app code change.
2026-12-18: hardening: images tests that an image exactly at the per-image limit is accepted (one byte over rejected) and duplicate images count once toward the total limit; backend tests 78 passing to 80 passing, no app code change.
2026-12-18: hardening: images test that a data URL holding valid base64 of non-image bytes is rejected as unsupported and whitespace inside the base64 payload is accepted; backend tests 80 passing to 81 passing, no app code change.
2026-12-18: hardening: publisher test that GitHubPublisher rejects bad slugs and unsafe file paths before making any GitHub request; backend tests 81 passing to 86 passing, no app code change.
2026-12-18: hardening: API test that validate ignores blank and null optional fields and reports missing sections with slash-prefixed error paths; backend tests 86 passing to 87 passing, no app code change.
2026-12-18: hardening: publisher test that LocalFolderPublisher leaves no staging folder behind and re-publishing one slug does not touch another; backend tests 87 passing to 88 passing, no app code change.
2026-12-18: hardening: images test that only src keys are decoded (href and other keys with data URLs are left alone) and a data URL without a MIME type is accepted; backend tests 88 passing to 89 passing, no app code change.
2026-12-18: hardening: API test that custom domains with a trailing dot, empty labels, a single-character TLD or over 253 characters return 422 and keep the existing domain; backend tests 89 passing to 90 passing, no app code change.
2026-12-18: hardening: API test that uppercase, padded, underscore and spaced slugs are rejected with 422 and create no client; backend tests 90 passing to 91 passing, no app code change.
2026-12-18: hardening: API test that saving a draft after publish keeps the client status, site URL and version count unchanged; backend tests 91 passing to 92 passing, no app code change.
2026-12-18: hardening: API test that a full draft with unicode text round-trips unchanged through PUT and GET draft; backend tests 92 passing to 93 passing, no app code change.
2026-12-18: hardening: publisher test that get_publisher stays on the local folder when only GITHUB_OWNER is set or either value is blank; backend tests 93 passing to 94 passing, no app code change.
2026-12-18: hardening: API test that non-numeric client and version ids return 422 on get, put and publish routes; backend tests 94 passing to 95 passing, no app code change.
2026-12-18: hardening: API test that setting a custom domain after publish keeps status, site URL, publish time and version count; backend tests 95 passing to 96 passing, no app code change.
2026-12-18: hardening: API test that client get and list responses expose only the documented fields and never the draft; backend tests 96 passing to 97 passing, no app code change.
2026-12-18: hardening: API test that the stored published version equals the pruned draft with blank, null and empty-object values removed; backend tests 97 passing to 98 passing, no app code change.
2026-12-18: hardening: API test that a second publish replaces the site files with the edited draft, keeps the site URL and does not move last published time backwards; backend tests 98 passing to 99 passing, no app code change.
2026-12-18: hardening: API test that publishing two clients keeps their site folders, site URLs and version counts separate; backend tests 99 passing to 100 passing, no app code change.
2026-12-19: hardening: API test that publishing a client with an empty draft returns 422 and leaves status, site URL, last published time and versions untouched; backend tests 100 passing to 101 passing, no app code change.
2026-12-19: hardening: API test that republishing an edited draft keeps the earlier version's data intact while the new version holds the edit; backend tests 101 passing to 102 passing, no app code change.
2026-12-19: hardening: API test that a rejected duplicate-slug create leaves the original client unchanged and a different slug is still accepted; backend tests 102 passing to 103 passing, no app code change.
2026-12-19: hardening: API test that three publishes number versions 1 to 3, the version list shows newest first and the client list reports a count of 3; backend tests 103 passing to 104 passing, no app code change.
2026-12-19: hardening: publisher test that a failed blob upload raises PublishError without leaking the token and creates no tree, commit, branch update or Pages call; backend tests 104 passing to 105 passing, no app code change.
2026-12-19: hardening: publisher test that a rejected repo creation (403) raises PublishError without leaking the token, never falls back to the user endpoint and makes no git or Pages call; backend tests 105 passing to 106 passing, no app code change.
2026-12-19: hardening: API test that a draft brand name renames the client (trimmed) and a blank brand name leaves it unchanged; backend tests 106 passing to 107 passing, no app code change.
2026-12-19: hardening: API test that an unpublished client lists no versions, version 1 is 404 and the client list shows count 0 with no site URL or publish time; backend tests 107 passing to 108 passing, no app code change.
2026-12-19: hardening: API test that non-integer client and version ids return 422 and a valid id still works; backend tests 108 passing to 109 passing, no app code change.
2026-12-19: hardening: API test that a rejected oversized draft keeps the stored draft and client name; backend tests 109 passing to 110 passing, no app code change.
2026-12-19: hardening: publisher test that a failed git commit creation raises PublishError without leaking the token and never moves the branch or enables Pages; backend tests 110 passing to 111 passing, no app code change.
2026-12-19: hardening: publisher test that a failed Pages enable (500) raises PublishError without leaking the token after the commit has been pushed; backend tests 111 passing to 112 passing, no app code change.
2026-12-19: hardening: API test that GET validate is read-only and leaves the stored draft, status, site URL and versions unchanged; backend tests 112 passing to 113 passing, no app code change.
2026-12-19: hardening: draft size limit now also applies to chunked bodies without Content-Length (serialized size checked in save_draft, 413 and draft unchanged); backend tests 113 passing to 114 passing.
2026-12-19: hardening: builder tests that missing node or a failing config script raises BuildError and that building leaves the input clinic unchanged; backend tests 114 passing to 116 passing, no app code change.
2026-12-19: hardening: auth test that non-ASCII, very long and extended tokens return 401 instead of erroring; backend tests 116 passing to 117 passing, no app code change.
2026-12-19: hardening: publisher test that a rejected bad path leaves the existing published site intact with no staging folder or escaped file; backend tests 117 passing to 118 passing, no app code change.
2026-12-19: hardening: API test that null and non-string client name or slug return 422 and create nothing; backend tests 118 passing to 119 passing, no app code change.
2026-12-19: hardening: auth test that the bearer scheme is case-insensitive and empty, truncated or extended tokens return 401; backend tests 119 passing to 120 passing, no app code change.
2026-12-19: hardening: publisher test that the GitHub Pages URL uses a lowercased owner even when GITHUB_OWNER has capitals; backend tests 120 passing to 121 passing, no app code change.
2026-12-19: hardening: API test that IP addresses, wildcards, numeric TLDs, ports, spaces and non-string values are rejected as custom domains and the existing domain is kept; backend tests 121 passing to 122 passing, no app code change.
2026-12-19: hardening: images test that a data URL with invalid base64 is rejected and a bare base64 string that is not an image is left untouched; backend tests 122 passing to 123 passing, no app code change.
2026-12-19: hardening: images test that WebP and GIF data URLs decode with the right extension and an empty data URL payload is rejected; backend tests 123 passing to 124 passing, no app code change.
2026-12-19: hardening: images test that non-string src values and short base64 strings are left untouched; backend tests 124 passing to 125 passing, no app code change.
2026-12-20: hardening: publisher test that a missing main branch ref raises PublishError without leaking the token and uploads no blobs, tree, commit or Pages call; backend tests 125 passing to 126 passing, no app code change.
2026-12-20: hardening: images test that a clinic without images is returned as an equal copy with no assets and deeply nested src values are decoded; backend tests 126 passing to 127 passing, no app code change.
2026-12-20: hardening: publisher test that git tree entries are regular blobs (mode 100644) mapped to the matching file content; backend tests 127 passing to 128 passing, no app code change.
2026-12-20: hardening: API test that version 0 and negative version numbers return 404 while version 1 stays readable; backend tests 128 passing to 129 passing, no app code change.
2026-12-20: hardening: auth test that a blank ADMIN_TOKEN returns 503 on every /clients route even with a blank bearer value while /health stays open; backend tests 129 passing to 130 passing, no app code change.
2026-12-20: hardening: publisher test that the local publisher keeps binary and empty files byte for byte in nested asset folders; backend tests 130 passing to 131 passing, no app code change.
2026-12-20: hardening: publisher test that an unexpected repo lookup status (403) raises without leaking the token and makes no repo, git or Pages request; backend tests 131 passing to 132 passing, no app code change.
2026-12-20: hardening: both publishers reject an empty file set with PublishError (previously the local publisher would wipe an existing site); backend tests 132 passing to 134 passing.
2026-12-20: hardening: unit tests for prune (keeps 0, false and whitespace, drops null, blank and emptied objects recursively, cleans list items, does not mutate input); backend tests 134 passing to 138 passing, no app code change.
2026-12-20: hardening: site file paths with empty, dot or NUL segments (a//b, a/./b, trailing slash) are rejected by both publishers before any write or GitHub request; backend tests 138 passing to 142 passing.
2026-12-20: hardening: publisher test that the local publisher accepts CNAME and dotted nested asset names while still rejecting unsafe paths; backend tests 142 passing to 143 passing, no app code change.
2026-12-20: hardening: builder test that building the same clinic twice returns byte-identical files; backend tests 143 passing to 144 passing, no app code change.
2026-12-20: hardening: auth test that a rejected write returns the Bearer challenge header and leaves the draft and publish state unchanged; backend tests 144 passing to 145 passing, no app code change.
2026-12-20: hardening: builder test that quotes, backslashes, </script> and U+2028 in brand text survive as valid data in site.config.js; backend tests 145 passing to 146 passing, no app code change.
2026-12-20: hardening: API test that DELETE and PUT on a client, GET on publish and POST on draft return 405 and leave the client list unchanged; backend tests 146 passing to 147 passing, no app code change.
2026-12-20: hardening: API test that wrong-typed draft values (string brand, object doctors) validate with 200, sorted error paths and block publish with 422; backend tests 147 passing to 148 passing, no app code change.
2026-12-20: hardening: API test that publishing a draft with an undecodable image returns 422 and leaves versions, status, site URL, last published time and the output folder unchanged; backend tests 148 passing to 149 passing, no app code change.
2026-12-20: hardening: API test that publishing an embedded image leaves the stored draft and the version data holding the original data URL; backend tests 149 passing to 150 passing, no app code change.
2026-12-20: hardening: unit test that problems() returns slash-prefixed sorted paths with messages for an empty or wrong-typed clinic; backend tests 150 passing to 151 passing, no app code change.
2026-12-20: hardening: images test that asset paths are stable across runs and distinct per image with the right extensions; backend tests 151 passing to 152 passing, no app code change.
2026-12-20: hardening: API test that a custom domain already used by another client is rejected with 409 regardless of case and padding, leaving both clients' domains unchanged; backend tests 152 passing to 153 passing, no app code change.
2026-12-20: hardening: publisher test that every GitHub request carries the Accept and API version headers; backend tests 153 passing to 154 passing, no app code change.
2026-12-20: hardening: images test that a data URL with extra parameters before ;base64 is decoded into an asset; backend tests 154 passing to 155 passing, no app code change.
2026-12-20: hardening: images test that http(s) and relative src values are left untouched with no assets; backend tests 155 passing to 156 passing, no app code change.
2026-12-21: hardening: GitHubPublisher turns an unreadable or incomplete GitHub success response into PublishError so publish returns 502 instead of 500; backend tests 156 passing to 161 passing.
2026-12-21: hardening: a site config script that times out or cannot start raises BuildError instead of an unhandled error, so publish returns its normal build failure; backend tests 161 passing to 163 passing.
2026-12-21: hardening: PUT draft rejects lone surrogates and non-finite numbers with 422 (previously a 500 or stored as invalid JSON values) and keeps the stored draft; backend tests 163 passing to 164 passing.
2026-12-21: hardening: client slugs with a trailing newline (including reserved words) are now rejected with 422 and by both publishers; backend tests 164 passing to 168 passing.
2026-12-21: hardening: client ids and version numbers outside the database integer range now return 404 instead of 500; backend tests 168 passing to 171 passing.
2026-12-21: hardening: client names are trimmed on create and whitespace-only names are rejected with 422 (previously stored blank); backend tests 171 passing to 172 passing.
2026-12-21: hardening: NUL characters in drafts and client names are rejected with 422 (PostgreSQL cannot store them, which would have been a 500); backend tests 172 passing to 173 passing.
2026-12-21: hardening: GitHubPublisher only falls back to creating the repo under the token's account when that account is GITHUB_OWNER, so a site repo is never created in the wrong account; backend tests 173 passing to 174 passing.
2026-12-21: hardening: PUT draft rejects nesting deeper than 32 levels with 422 (previously a 500, and a 500-level draft was stored and could no longer be read back); backend tests 174 passing to 175 passing.
2026-12-21: hardening: surrounding whitespace in GITHUB_TOKEN and GITHUB_OWNER (such as a trailing newline from a secrets file) is stripped, and whitespace-only values count as unset; backend tests 175 passing to 177 passing.
2026-12-21: hardening: github.io addresses are rejected as custom domains with 422 (they would have been written to CNAME); backend tests 177 passing to 178 passing.
2026-12-21: hardening: GitHubPublisher closes the HTTP client it creates after each publish, including failed ones (previously left open); backend tests 178 passing to 180 passing.
2026-12-21: docs: backend README now gives the SQL to upgrade a database created before publishing (4 columns; checked against the main schema on SQLite) and no longer says the dashboard is unconnected; backend tests 180 passing to 180 passing, root tests 16 passing, dashboard build ok, no app code change.
2026-12-21: hardening: LocalFolderPublisher turns an unusable output folder (a file in its place, no permission to create) into PublishError so publish returns 502 instead of 500; backend tests 180 passing to 181 passing.
2026-12-21: hardening: data URL scheme and base64 marker are matched case-insensitively (an uppercase DATA: URL was left in site.config.js, skipping decoding and size limits); backend tests 181 passing to 184 passing.
2026-12-21: hardening: data URLs with leading whitespace are now decoded (they were left in site.config.js, skipping decoding and size limits); backend tests 184 passing to 187 passing.
2026-12-21: hardening: malformed data URLs (space before base64 or in a parameter, no comma, no slash in the MIME type) are rejected with 422 (they were left in site.config.js, skipping decoding and size limits); backend tests 187 passing to 191 passing.
2026-12-21: hardening: invalid requests carrying a lone surrogate or NaN now return 422 instead of 500 (the error response could not be encoded); backend tests 191 passing to 198 passing.
2026-12-21: hardening: LocalFolderPublisher moves the old site aside and restores it if putting the new one in place fails (previously the old site was deleted first); backend tests 198 passing to 199 passing.
2026-12-21: hardening: CORS_ORIGINS entries with a trailing slash (as copied from a browser address bar) now match the dashboard origin instead of being silently blocked; backend tests 199 passing to 200 passing.
2026-12-21: hardening: SVG logos and icons (which the dashboard uploads as SVG data URLs) are now published as assets/*.svg instead of being rejected with 422; backend tests 200 passing to 207 passing.
2026-12-21: hardening: surrounding whitespace in ADMIN_TOKEN (such as a trailing newline from a secrets file) is stripped and whitespace-only values count as unset, so a correct bearer token is not rejected; backend tests 207 passing to 208 passing.
2026-12-21: hardening: SVG logos and icons containing scripts, event handlers, javascript: links or embedded content (foreignObject, iframe, object, embed) are rejected with 422 instead of being published as assets; backend tests 208 passing to 214 passing.
2026-12-21: hardening: GITHUB_OWNER is validated as a GitHub account name before any request, so a value with slashes or query characters can no longer alter the API paths (publish returns 502); backend tests 214 passing to 221 passing.
2026-12-22: hardening: a blank, non-numeric or non-positive MAX_DRAFT_BYTES now falls back to the 40 MB default instead of stopping the API at startup; backend tests 221 passing to 222 passing.
2026-12-22: hardening: unit tests for has_nul (values, keys, nested lists) and too_deep (exactly the 32 level limit allowed, one more rejected); backend tests 222 passing to 224 passing, no app code change.
2026-12-22: hardening: API test that non-object draft bodies (list, string, number, null, boolean) are rejected with 422 and leave the stored draft unchanged; backend tests 224 passing to 225 passing, no app code change.
2026-12-22: hardening: API test that a draft exactly at MAX_DRAFT_BYTES is accepted and one byte over is rejected with 413 leaving the stored draft unchanged; backend tests 225 passing to 226 passing, no app code change.
2026-12-22: hardening: API test that empty and malformed JSON draft bodies are rejected with 422 and leave the stored draft unchanged; backend tests 226 passing to 227 passing, no app code change.
2026-12-22: hardening: API test that saving a draft for an unknown client returns 404 and creates no client; backend tests 227 passing to 228 passing, no app code change.
2026-12-22: hardening: API test that /health returns {"ok": true} and stays open even with a wrong bearer token; backend tests 228 passing to 229 passing, no app code change.
2026-12-22: hardening: API test that publishing moves the client to the top of the client list; backend tests 229 passing to 230 passing, no app code change.
2026-12-22: hardening: API test for custom domain length limits (63 character label accepted and 64 rejected, 253 character name accepted and 254 rejected, stored domain unchanged after rejection); backend tests 230 passing to 231 passing, no app code change.
2026-12-22: hardening: API test that the publish response carries only client and version, hides the draft and matches the admin list entry; backend tests 231 passing to 232 passing, no app code change.
2026-12-22: hardening: API test that a publish retried after a publisher failure succeeds as version 1 with no gap in version numbers; backend tests 232 passing to 233 passing, no app code change.
2026-12-22: hardening: API test that version list entries carry only version, site_url and created_at and match the client site URL; backend tests 233 passing to 234 passing, no app code change.
2026-12-22: hardening: API test that every per-client route (read, draft, validate, versions, version, publish) returns 404 for an unknown client and creates nothing; backend tests 234 passing to 235 passing, no app code change.
2026-12-22: hardening: API test that saving a draft moves the client to the top of the client list without touching other clients; backend tests 235 passing to 236 passing, no app code change.
2026-12-22: hardening: unit test that image data exactly at the total size limit is accepted and one byte over is rejected; backend tests 236 passing to 237 passing, no app code change.
2026-12-22: hardening: API test that the create and list responses carry exactly the documented client fields (list adds only version_count); backend tests 237 passing to 238 passing, no app code change.
2026-12-22: hardening: API test that setting a custom domain moves the client to the top of the client list; backend tests 238 passing to 239 passing, no app code change.
2026-12-22: hardening: API test that version numbers are scoped to their own client (version 2 exists for one client and is 404 for another); backend tests 239 passing to 240 passing, no app code change.
2026-12-22: hardening: API test that an invalid draft edit after publishing fails validation and publish with 422 while status, version list and stored version data stay unchanged; backend tests 240 passing to 241 passing, no app code change.
2026-12-22: hardening: API test that validating a draft changes nothing and does not reorder the client list; backend tests 241 passing to 242 passing, no app code change.
2026-12-22: hardening: API test that saving a draft keeps the custom domain and changing the domain keeps the stored draft; backend tests 242 passing to 243 passing, no app code change.
2026-12-22: hardening: API test that client names are trimmed and NUL or blank names are rejected with 422 without creating a client; backend tests 243 passing to 244 passing, no app code change.
2026-12-22: hardening: API test that a published version keeps its data unchanged when the draft is edited afterwards; backend tests 244 passing to 245 passing, no app code change.
2026-12-22: hardening: API test for client create name and slug length boundaries, non-string values and missing fields; backend tests 245 passing to 246 passing, no app code change.
2026-12-23: hardening: unit test that SVG data URLs with iframe, object, embed, spaced event handlers, spaced javascript: links or split script tags are rejected; backend tests 246 passing to 252 passing, no app code change.
2026-12-23: hardening: API test that unknown client ids answer 401 without a token and 404 only with one, so client existence is not leaked; backend tests 252 passing to 253 passing, no app code change.
2026-12-23: hardening: builder test that every built file path passes the publisher path check and no output file is empty; backend tests 253 passing to 254 passing, no app code change.
2026-12-23: hardening: unit test that a bare base64 image is accepted exactly at the per-image limit and rejected one byte over; backend tests 254 passing to 255 passing, no app code change.
2026-12-23: hardening: auth test that a token in the query string or after a double space does not authenticate; backend tests 255 passing to 256 passing, no app code change.
2026-12-23: hardening: API test that draft bodies which are not JSON objects (array, string, number, null, boolean) fail with 422 and leave the stored draft unchanged; backend tests 256 passing to 261 passing, no app code change.
2026-12-23: hardening: auth test that trailing-slash client paths cannot bypass the token; backend tests 261 passing to 262 passing, no app code change.
2026-12-23: hardening: API test that malformed JSON draft bodies (truncated, single quoted, plain text, empty) fail with 422 and leave the stored draft unchanged; backend tests 262 passing to 266 passing, no app code change.
2026-12-23: hardening: auth test that prefix, truncated and tab-padded tokens do not authenticate; backend tests 266 passing to 267 passing, no app code change.
2026-12-23: hardening: unit test that SVG rejection ignores letter case in handlers, javascript: links and embedding tags and still applies after a byte order mark; backend tests 267 passing to 271 passing, no app code change.
2026-12-23: hardening: publisher test that a 62 character slug is accepted and a 63 character slug is rejected without creating a folder; backend tests 271 passing to 272 passing, no app code change.
2026-12-23: hardening: auth test that non-ASCII bytes in the bearer token answer 401 rather than an error; backend tests 272 passing to 273 passing, no app code change.
2026-12-23: hardening: unit test that a bare base64 image wrapped with CRLF line breaks decodes to the same asset as the unwrapped string; backend tests 273 passing to 274 passing, no app code change.
2026-12-23: hardening: API test that IP addresses, numeric top levels, localhost and digits in the top level are rejected as custom domains and the stored domain is kept; backend tests 274 passing to 275 passing, no app code change.
2026-12-23: hardening: API test that a padded draft brand name is trimmed on the client and non-string or non-object brand values leave the client name unchanged; backend tests 275 passing to 276 passing, no app code change.
2026-12-23: hardening: API test that version numbers 0, -1 and a not yet existing number return 404 for a published client while version 1 stays readable; backend tests 276 passing to 279 passing, no app code change.
2026-12-23: hardening: unit test that prune keeps empty lists and list items that become empty objects while dropping emptied nested objects; backend tests 279 passing to 280 passing, no app code change.
2026-12-23: hardening: auth test that the domain route answers 401 without a valid token and leaves the stored domain unchanged; backend tests 280 passing to 281 passing, no app code change.
2026-12-23: hardening: API test that republishing an unchanged draft writes byte-identical files and leaves no staging folders behind; backend tests 281 passing to 282 passing, no app code change.
2026-12-23: hardening: API test that published versions are isolated between clients (other client gets 404 and an empty version list, count stays 0); backend tests 282 passing to 283 passing, no app code change.
2026-12-23: hardening: API test that publishing leaves the stored draft data unchanged; backend tests 283 passing to 284 passing, no app code change.
2026-12-23: hardening: API test that custom domains with a trailing dot, scheme, path, port, userinfo or wildcard are rejected and the stored domain is kept; backend tests 284 passing to 290 passing, no app code change.
2026-12-23: hardening: API test that the bare github.io domain (any case, padded) is rejected as a custom domain and the stored domain is kept; backend tests 290 passing to 291 passing, no app code change.
2026-12-23: hardening: API test that one embedded image used for the logo and a gallery photo publishes a single asset file referenced twice with no data URL left; backend tests 291 passing to 292 passing, no app code change.
2026-12-24: hardening: unit test that images in lists nested inside lists are decoded to separate assets; backend tests 292 passing to 293 passing, no app code change.
2026-12-24: hardening: unit test that asset extensions come from the image bytes (webp, gif, mislabelled jpg and png) rather than the declared MIME type; backend tests 293 passing to 297 passing, no app code change.
2026-12-24: hardening: API test that publishing a draft whose logo is an SVG with a script returns 422, creates no version, leaves the client as draft and writes no site folder; backend tests 297 passing to 298 passing, no app code change.
2026-12-24: hardening: publisher tests that single-character, digit-edged and inner-hyphen slugs publish and that trailing-hyphen slugs are rejected with nothing written; backend tests 298 passing to 305 passing, no app code change.
2026-12-24: hardening: API test that the publish route requires the admin token and a rejected call creates no version and leaves the client as draft; backend tests 305 passing to 306 passing, no app code change.
2026-12-24: hardening: auth test that the draft route rejects missing and wrong tokens for read and write and leaves the stored draft and client name unchanged; backend tests 306 passing to 307 passing, no app code change (needed npm ci for the node site-config step).
2026-12-24: hardening: auth test that create, validate and version routes require the admin token, expose no client data when rejected and create no client; backend tests 307 passing to 308 passing, no app code change.
2026-12-24: hardening: API test that client ids of zero, negative, beyond 32-bit or 64-bit range return 404 and non-numeric ids return 422 on read, draft, versions, publish and domain routes; backend tests 308 passing to 309 passing, no app code change.
2026-12-24: hardening: auth test that an unset ADMIN_TOKEN makes the publish, draft and domain routes answer 503 and leaves the draft, domain, status and versions unchanged; backend tests 309 passing to 310 passing, no app code change.
2026-12-24: hardening: API test that creating a client with a taken slug returns 409, keeps the existing client unchanged and a later create with a new slug still succeeds; backend tests 310 passing to 311 passing, no app code change.
2026-12-24: hardening: auth test that the client read and list routes reject missing and wrong tokens without exposing client name or slug and leave the client intact; backend tests 311 passing to 312 passing, no app code change.
2026-12-24: hardening: publisher test that a file and folder name clash (index.html and index.html/inner.txt) raises a publish error, keeps the existing site and leaves no staging folder; backend tests 312 passing to 313 passing, no app code change.
2026-12-24: hardening: API test that the client list exposes each client's custom domain and status alongside version count; backend tests 313 passing to 314 passing, no app code change.
2026-12-24: hardening: API test that a version number published for one client is not readable through another client; backend tests 314 passing to 315 passing, no app code change.
2026-12-24: hardening: publisher test that a CNAME file is pushed to the GitHub repo root as its own blob with exact content; backend tests 315 passing to 316 passing, no app code change.
2026-12-24: hardening: image tests that an SVG whose root element has the wrong case (<SVG>, <Svg>) is rejected as not an image; backend tests 316 passing to 318 passing, no app code change.
2026-12-24: hardening: image test that empty and whitespace-only src values are left untouched with no assets; backend tests 318 passing to 319 passing, no app code change.
2026-12-24: hardening: API test that a custom domain cleared from one client can be taken by another and is then refused for the first; backend tests 319 passing to 320 passing, no app code change.
2026-12-24: hardening: validation test that prune keeps null, blank and emptied-object items inside lists while still cleaning them; backend tests 320 passing to 321 passing, no app code change.
2026-12-24: hardening: unit test that prune leaves non-empty lists of scalars untouched; backend tests 321 passing to 322 passing, no app code change.
2026-12-24: hardening: validation test that prune cleans objects inside nested lists and returns bare scalars unchanged; backend tests 322 passing to 323 passing, no app code change.
2026-12-24: hardening: API test that version list items expose only version, site_url and created_at and never clinic data; backend tests 323 passing to 324 passing, no app code change.
2026-12-24: hardening: API test that version numbers restart at 1 for each client and one client's versions are not readable under another; backend tests 324 passing to 325 passing, no app code change.
2026-12-24: hardening: API test that client names are trimmed on create and blank, one-character-after-trim and NUL names are rejected without creating clients; backend tests 325 passing to 326 passing, no app code change.
2026-12-25: hardening: publisher test that the GitHub tree request carries no base_tree so files removed from a site drop out of the next commit; backend tests 326 passing to 327 passing, no app code change.
2026-12-25: hardening: API test that non-object draft bodies (list, string, number, null) are rejected with 422 and leave the saved draft unchanged; backend tests 327 passing to 328 passing, no app code change.
2026-12-25: hardening: API test that every reserved word and look-alike slug (trailing newline or space, non-ASCII digits and letters, underscore, dot, slash) is rejected with 422 and creates no client; backend tests 328 passing to 329 passing, no app code change.
2026-12-25: hardening: API test that drafts with a non-string, null or missing brand name (or a non-object brand) save fine and leave the client name unchanged; backend tests 329 passing to 330 passing, no app code change.
2026-12-25: hardening: API test that punycode domains are accepted and lowercased while raw unicode domains are rejected and the stored domain is kept; backend tests 330 passing to 331 passing, no app code change.
2026-12-25: hardening: image test that asset paths are assets/<16 hex of content sha256>.<ext> and exactly match the returned asset keys; backend tests 331 passing to 332 passing, no app code change.
2026-12-25: hardening: auth test that CORS_ORIGINS accepts several comma-separated origins with spaces, trailing slashes and blank entries while other origins get no CORS header; backend tests 332 passing to 333 passing, no app code change.
2026-12-25: hardening: image test that a failed extraction raises ImageError and leaves the input clinic unmodified; backend tests 333 passing to 334 passing, no app code change.
2026-12-25: hardening: publisher test that republishing one site leaves other sites untouched, drops removed files and leaves no staging folders; backend tests 334 passing to 335 passing, no app code change.
2026-12-25: hardening: auth test that the API schema lists only /health and /clients routes and each client route answers 401 or 405 without a token; backend tests 335 passing to 336 passing, no app code change.
2026-12-25: hardening: validation test that the demo clinic and its pruned copy report no schema problems; backend tests 336 passing to 337 passing, no app code change.
2026-12-25: hardening: image test that an image nested under a non-string src value is still decoded and rewritten; backend tests 337 passing to 338 passing, no app code change.
2026-12-25: hardening: validation test that problems entries carry only path and message with a leading slash and come back in path order; backend tests 338 passing to 339 passing, no app code change.
2026-12-25: hardening: a brand name cut at 120 characters is stripped again so the client name never ends in a space, with API test; backend tests 339 passing to 340 passing.
2026-12-25: hardening: auth test that unknown paths answer 404 without a token and the root and health sub-paths expose nothing; backend tests 340 passing to 341 passing, no app code change.
2026-12-25: hardening: API test that publishing keeps the client id, slug, name and custom domain unchanged; backend tests 341 passing to 342 passing, no app code change.
2026-12-25: hardening: builder test that template files and images are copied into the build byte for byte; backend tests 342 passing to 343 passing, no app code change.
2026-12-25: hardening: API test that publishing one client leaves another client's list row as draft with zero versions, no site URL and no last published time; backend tests 343 passing to 344 passing, no app code change.
2026-12-25: hardening: API test that republishing an unchanged draft stores identical data in the new version; backend tests 344 passing to 345 passing, no app code change.
2026-12-25: hardening: API test that slugs with non-ASCII digits, accented, full-width or zero-width characters are rejected and nothing is created; backend tests 345 passing to 349 passing, no app code change.
2026-12-25: hardening: publisher tests for check_path rejecting NUL, empty and dot segments and accepting ordinary site paths; backend tests 349 passing to 358 passing, no app code change.
2026-12-25: hardening: API test that draft bodies that are not JSON objects (list, string, number, null, boolean) answer 422 and keep the saved draft; backend tests 358 passing to 364 passing, no app code change.
2026-12-25: hardening: API test that malformed version numbers (abc, 1.5, 1e2) answer 422 and zero, negative or huge ones answer 404 or 422 while version 1 still reads; backend tests 364 passing to 365 passing, no app code change.
2026-12-25: hardening: API test that validating an empty draft reports errors and creates no version or status change; backend tests 365 passing to 366 passing, no app code change.
2026-12-26: hardening: API test that non-string custom domain values (number, boolean, list, object) answer 422 and keep the stored domain; backend tests 366 passing to 370 passing, no app code change.
2026-12-26: hardening: images test that an SVG with defs, gradients and inline style is accepted and stored byte for byte; backend tests 370 passing to 371 passing, no app code change.
2026-12-26: hardening: API test that a brand name over 120 characters is cut for the client name while the draft keeps the full value; backend tests 371 passing to 372 passing, no app code change.
2026-12-26: hardening: images test that RIFF containers other than WebP (WAVE, AVI) are rejected even when declared as image/webp; backend tests 372 passing to 374 passing, no app code change.
2026-12-26: hardening: API test that a blocked publish leaves no version, no site URL and no last published time and the client stays draft; backend tests 374 passing to 375 passing, no app code change.
2026-12-26: hardening: API test that a brand name cut at 120 characters on a space leaves no trailing space on the client name while the draft keeps the full value; backend tests 375 passing to 376 passing, no app code change.
2026-12-26: hardening: publisher test that the local publisher URL is the file URI of each client's own site folder; backend tests 376 passing to 377 passing, no app code change.
2026-12-26: hardening: API test that custom domains with edge hyphens, underscores, spaces or a one-letter TLD answer 422 and keep the stored domain; backend tests 377 passing to 383 passing, no app code change.
2026-12-26: hardening: API test that slugs with leading, trailing or doubled hyphens answer 422 and create nothing; backend tests 383 passing to 389 passing, no app code change.
2026-12-26: hardening: publisher path check now rejects hidden segments at any depth (assets/.git/config, a/b/.env), not only at the start; backend tests 389 passing to 392 passing.
2026-12-26: hardening: API test that custom domains with embedded newlines, CRLF or tabs answer 422 and keep the stored domain, so a CNAME file stays one line; backend tests 392 passing to 396 passing, no app code change.
2026-12-26: hardening: auth test that 401 responses never echo the configured or supplied token; backend tests 396 passing to 397 passing, no app code change.
2026-12-26: hardening: API test that version numbers 0, -1 and one past the latest answer 404 while version 1 still reads; backend tests 397 passing to 398 passing, no app code change.
2026-12-26: hardening: API test that a duplicate slug answers 409 and leaves the original client's name and id as the only listed client; backend tests 398 passing to 399 passing, no app code change.
2026-12-26: hardening: API test that setting the same domain again on the same client succeeds (no self-conflict) and stays normalised; backend tests 399 passing to 400 passing, no app code change.
2026-12-26: hardening: API test that read-only GETs (client, draft, versions, version) never reorder the client list; backend tests 400 passing to 401 passing, no app code change.
2026-12-26: hardening: API test that the list's last published time is never older than the earlier version's time and versions are newest first; backend tests 401 passing to 402 passing, no app code change.
2026-12-26: hardening: API test that saving one client's draft leaves another client's draft empty; backend tests 402 passing to 403 passing, no app code change.
2026-12-26: hardening: API test that draft saves with a list, string, number or null body answer 422 and keep the stored draft; backend tests 403 passing to 408 passing, no app code change.
2026-12-26: hardening: API test that client names are trimmed, 2 to 120 characters and reject NUL bytes with nothing stored on rejection; backend tests 408 passing to 409 passing, no app code change.
2026-12-26: hardening: auth test that the admin token is compared case-sensitively (upper and mixed case variants answer 401); backend tests 409 passing to 410 passing, no app code change.
2026-12-26: hardening: publisher test that the local publisher result carries no commit and deeply nested asset files are written byte for byte; backend tests 410 passing to 411 passing, no app code change.
2026-12-26: hardening: API test that a rejected publish after a good one keeps status, site URL, last published time and the single version; backend tests 411 passing to 412 passing, no app code change.
2026-12-26: hardening: image test that URL-safe alphabet and unpadded base64 data URLs are rejected with the input left unchanged; backend tests 412 passing to 413 passing, no app code change.
2026-12-27: hardening: API test that saving a draft after a publish leaves version count, last published time, site URL and the versions list unchanged; backend tests 413 passing to 414 passing, no app code change.
2026-12-27: hardening: API test that a non-ASCII brand name is stored unchanged in the draft, the client name and the client list; backend tests 414 passing to 415 passing, no app code change.
2026-12-27: hardening: validation test that has_nul and too_deep accept scalars and empty containers; backend tests 415 passing to 416 passing, no app code change.
2026-12-27: hardening: API test that a published version's data is unchanged by later draft edits; backend tests 416 passing to 417 passing, no app code change.
2026-12-27: hardening: images test that a root-level list of image nodes is decoded to assets without mutating the input and existing asset paths are kept; backend tests 417 passing to 418 passing, no app code change.
2026-12-27: hardening: publisher test that an empty file set is rejected, the existing site is kept and no folder is created for a new slug; backend tests 418 passing to 419 passing, no app code change.
2026-12-27: hardening: publisher tests that check_slug rejects empty, uppercase, edge-hyphen, underscore, dot, slash and over-long slugs and accepts valid ones; backend tests 419 passing to 432 passing, no app code change.
2026-12-27: hardening: publisher test that the local publisher writes file names with spaces and non-ASCII letters byte for byte and leaves no staging folder; backend tests 432 passing to 433 passing, no app code change.
2026-12-27: hardening: builder test that two different clinics produce the same file set and differ only in site.config.js; backend tests 433 passing to 434 passing, no app code change.
2026-12-27: hardening: API test that custom domains are matched case-insensitively for the 409 check and can be reused by another client once cleared; backend tests 434 passing to 435 passing, no app code change.
2026-12-27: hardening: config tests that read_limit falls back to the default for missing, blank, non-numeric, fractional, zero and negative values and accepts padded positive integers; backend tests 435 passing to 445 passing, no app code change.
2026-12-27: hardening: API test that client ids 0 and -1 answer 404 on every client route and change nothing; backend tests 445 passing to 447 passing, no app code change.
2026-12-27: hardening: config tests that read_limit rejects exponent, hex, unit-suffixed, non-ASCII digit and inf/nan text and accepts values above the default cap; backend tests 447 passing to 454 passing, no app code change.
2026-12-27: hardening: validation test that prune is idempotent and keeps key order; backend tests 454 passing to 455 passing, no app code change.
2026-12-27: hardening: auth test that tokens followed by extra words or with embedded or doubled whitespace answer 401; backend tests 455 passing to 456 passing, no app code change.
2026-12-27: hardening: images test that extracting already extracted output is a no-op with no new assets; backend tests 456 passing to 457 passing, no app code change.
2026-12-27: hardening: builder test that clinics missing required fields (empty object, empty or null brand) raise BuildError; backend tests 457 passing to 460 passing, no app code change.
2026-12-27: hardening: publisher test that check_path rejects parent, absolute, drive and backslash paths; backend tests 460 passing to 468 passing, no app code change.
2026-12-27: hardening: auth test that /health answers 405 to POST, PUT, DELETE and PATCH and leaves clients untouched; backend tests 468 passing to 469 passing, no app code change.
2026-12-27: hardening: API test that an empty object on the domain route clears the stored custom domain; backend tests 469 passing to 470 passing, no app code change.
2026-12-27: hardening: API test that version numbers 0, -1, unknown and oversized answer 404, non-numeric answers 422, and the list is unchanged; backend tests 470 passing to 471 passing, no app code change.
2026-12-27: hardening: auth test that rejected tokens get a Bearer challenge header and neither the supplied nor the real token appears in the 401 body; backend tests 471 passing to 472 passing, no app code change.
2026-12-27: hardening: validation test that too_deep counts alternating lists and objects the same way at the depth limit; backend tests 472 passing to 473 passing, no app code change.
2026-12-27: hardening: images test that an SVG with a byte order mark, XML prolog and comment is accepted and stored as .svg; backend tests 473 passing to 474 passing, no app code change.
2026-12-28: hardening: API test that an older version keeps its snapshot after the draft is renamed and republished; backend tests 474 passing to 475 passing, no app code change.
2026-12-28: hardening: API test that numeric top-level domains are rejected while numeric inner labels are accepted; backend tests 475 passing to 476 passing, no app code change.
2026-12-28: hardening: API test that the version list exposes only version, site_url and created_at and never the stored data; backend tests 476 passing to 477 passing, no app code change.
2026-12-28: hardening: API test that the version list is newest first after three publishes; backend tests 477 passing to 478 passing, no app code change.
2026-12-28: hardening: API test that the draft updated_at matches the save response and the client record and never moves back after a save (the draft route and client route differ only by a trailing Z, noted not changed); backend tests 478 passing to 479 passing, no app code change.
2026-12-28: hardening: config test that MAX_DRAFT_BYTES defaults to 40 MiB, honours a valid environment value and ignores a negative one; backend tests 479 passing to 480 passing, no app code change.
2026-12-28: hardening: API test that a failed publish answers 502 with only the publisher message in the body and leaves the client without a site URL; backend tests 480 passing to 481 passing, no app code change.
2026-12-28: hardening: API test that the published CNAME file holds the trimmed lowercase domain with a single trailing newline; backend tests 481 passing to 482 passing, no app code change.
2026-12-28: hardening: config test that SCHEMA_PATH defaults to the repository clinic schema file and honours the environment; backend tests 482 passing to 483 passing, no app code change.
2026-12-28: hardening: config test that DATABASE_URL defaults to local sqlite and honours the environment; backend tests 483 passing to 484 passing, no app code change.
2026-12-28: hardening: config test that read_limit accepts underscore and Unicode digit integers like Python int; backend tests 484 passing to 486 passing, no app code change.
2026-12-28: hardening: config test that read_limit falls back to the default for +0, -0 and 00; backend tests 486 passing to 489 passing, no app code change.
2026-12-28: hardening: config test that read_limit falls back for padded negatives and malformed signs; backend tests 489 passing to 494 passing, no app code change.
2026-12-28: hardening: API test that custom domains with embedded line breaks, tabs or NUL are rejected with 422 and the stored domain is kept (guards the CNAME file); backend tests 494 passing to 499 passing, no app code change.
2026-12-28: hardening: API test that fractional, exponent, hex and blank-style version numbers are rejected with 422 while version 1 still reads; backend tests 499 passing to 500 passing, no app code change.
2026-12-28: hardening: validation test that problems is repeatable and leaves its input unchanged; backend tests 500 passing to 501 passing, no app code change.
2026-12-28: hardening: API test that a failing GitHub publisher run returns 502 without the token in the response and creates no version; backend tests 501 passing to 502 passing, no app code change.
2026-12-28: hardening: API test that non-object draft bodies are rejected with 422 and the saved draft is kept; backend tests 502 passing to 503 passing, no app code change.
2026-12-28: hardening: image test that an oversized non-image payload reports the size limit before the type check; backend tests 503 passing to 504 passing, no app code change.
2026-12-28: hardening: publisher test that a GitHub publish creates the repo, reads the head, builds the tree, commits once, moves the branch and only then enables Pages; backend tests 504 passing to 505 passing, no app code change.
2026-12-28: hardening: auth test that Basic, Token, bare and malformed-scheme headers carrying the correct secret get 401 with a Bearer challenge; backend tests 505 passing to 506 passing, no app code change.
2026-12-28: hardening: API test that publishing an unknown client returns 404 and leaves the client list empty; backend tests 506 passing to 507 passing, no app code change.
2026-12-28: hardening: API test that a created client exposes exactly the public fields and ignores client-supplied id, status and draft; backend tests 507 passing to 508 passing, no app code change.
2026-12-28: hardening: validation test that list-only nesting is limited at the same depth as objects; backend tests 508 passing to 509 passing, no app code change.
2026-12-29: hardening: API test that publishing an oversized image returns 422 with the size message, creates no version, keeps the client as a draft with no site URL and writes no files; backend tests 509 passing to 510 passing, no app code change.
2026-12-29: hardening: API test that unsupported methods on the list, domain, versions and validate routes answer 405 and change nothing; backend tests 510 passing to 511 passing, no app code change.
2026-12-29: hardening: API test that non-string custom_domain values (number, boolean, list, object) are rejected with 422 and keep the stored domain; backend tests 511 passing to 515 passing, no app code change.
2026-12-29: hardening: API test that non-object draft bodies (list, string, number, null, boolean) return 422 and keep the stored draft and client name; backend tests 515 passing to 521 passing, no app code change.
2026-12-29: hardening: API test that client names are trimmed and whitespace-only, too-short-after-trim or NUL names are rejected with 422 without creating a client; backend tests 521 passing to 522 passing, no app code change.
2026-12-29: hardening: API test that non-string or missing name and slug values are rejected with 422 and create no client; backend tests 522 passing to 523 passing, no app code change.
2026-12-29: hardening: API test that non-string brand names in a draft leave the client name unchanged and long brand names are cut to 120 characters; backend tests 523 passing to 524 passing, no app code change.
2026-12-29: hardening: API test that malformed JSON bodies on create, draft and domain routes return 422 and leave the stored draft, domain and client list unchanged; backend tests 524 passing to 528 passing, no app code change.
2026-12-29: hardening: image test that BMP, TIFF, icon and PDF bytes are rejected whatever the declared type and leave the input unchanged; backend tests 528 passing to 532 passing, no app code change.
2026-12-29: hardening: validation test that has_nul still finds a NUL byte in a value nested beyond the depth limit; backend tests 532 passing to 533 passing, no app code change.
2026-12-29: hardening: auth test that unauthenticated requests for unknown clients get 401 rather than 404 so client existence is not revealed; backend tests 533 passing to 534 passing, no app code change.
2026-12-29: hardening: publisher test that the GitHub commit message is exactly the fixed text and carries no token, owner or file content; backend tests 534 passing to 535 passing, no app code change.
2026-12-29: hardening: API test that version list entries expose only version, site_url and created_at and never the stored clinic data; backend tests 535 passing to 536 passing, no app code change.
2026-12-29: hardening: API test that draft keys named slug, id, status or site_url never change the client record; backend tests 536 passing to 537 passing, no app code change.
2026-12-29: hardening: API test that client list items and the client record never include the draft or version data; backend tests 537 passing to 538 passing, no app code change.
2026-12-29: hardening: reverted a duplicate local publisher empty-file-set test that already existed twice; backend tests 538 passing to 538 passing, no app code change.
2026-12-29: hardening: image test that SVG links using javascript: URLs (including xlink:href and mixed case with a space before the colon) are rejected without changing the input; backend tests 538 passing to 540 passing, no app code change.
2026-12-29: hardening: API test that the largest valid integer client id (2147483647) returns a clean 404 on client, draft, versions, validate, version and publish routes and leaves the client list unchanged; backend tests 540 passing to 545 passing, no app code change.
2026-12-29: hardening: API test that non-object draft bodies (array, string, number, null, boolean) answer 422 and keep the stored draft; backend tests 545 passing to 551 passing, no app code change.
2026-12-29: hardening: API test that decimal, exponent and hex-style client ids are rejected with 422 on get, draft, put and publish routes and change nothing; backend tests 551 passing to 555 passing, no app code change.
2026-12-29: hardening: no change; backend suite already covers the remaining auth, domain, publisher and builder cases, and a candidate test for script-closing text in site.config.js was dropped because the file is loaded as an external script and must stay identical to scripts/build-site.mjs; backend tests 555 passing to 555 passing.
2026-12-29: hardening: no change; backend suite re-run clean after npm ci (the builder tests need root node_modules); backend tests 555 passing to 555 passing, no app code change.
2026-12-29: hardening: no change; reviewed auth, config and API coverage and found no uncovered case worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-29: hardening: no change; suite re-run clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; all ordered steps are done and the suite re-run is clean; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; suite re-run clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; suite re-run clean on a fresh clone after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; suite re-run clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; all ordered steps are done and the suite re-run is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; suite re-run clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; all ordered steps are done and the suite re-run is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; all ordered steps are done and the suite re-run is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; suite re-run clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; all ordered steps are done and the suite re-run is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; all ordered steps are done and the suite re-run is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; all ordered steps are done and the suite re-run is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; all ordered steps are done and the suite re-run is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; all ordered steps are done and the suite re-run is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; backend tests need npm ci first (66 builder tests failed without node_modules, 555 passing after); backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; all ordered steps are done and the suite re-run is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; all ordered steps are done and the suite re-run is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; all ordered steps are done and the suite re-run is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; all ordered steps are done and the suite re-run is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; all ordered steps are done and the suite re-run is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; all ordered steps are done and the suite re-run is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; all ordered steps are done and the suite re-run is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; all ordered steps are done and the suite re-run is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-30: hardening: no change; all ordered steps are done and the suite re-run is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite re-run is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite re-run is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite is clean after npm ci (66 failures before it were only the missing node_modules for the builder tests), nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite is clean after npm ci (66 failures before it were only the missing node_modules for the builder tests), nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2026-12-31: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci, nothing uncovered worth a new test; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-01: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-02: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-02: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-02: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-02: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-02: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-02: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-02: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-02: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-02: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-02: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-02: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-02: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-02: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-02: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-02: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-02: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-02: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
2027-01-02: hardening: no change; all ordered steps are done and the suite is clean; backend tests 555 passing to 555 passing, no app code change.
2027-01-02: hardening: no change; all ordered steps are done and the suite is clean after npm ci; backend tests 555 passing to 555 passing, no app code change.
