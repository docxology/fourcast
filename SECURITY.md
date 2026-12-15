# Security and operator privacy

FourCast is a single-user application for a trusted computer. Keep the bridge on loopback. Avoid network tunnels, reverse proxies, public hosting and shared browser profiles. Do not embed the operator tab in a captured scene.

## Access

The launcher gives the browser a random per-launch key in the URL fragment. The page removes the fragment from the address bar and keeps the key in tab storage. Treat the launch URL, browser session and developer tools as sensitive. Relaunch the server to invalidate the key. Software or browser extensions with access to your session may also control the bridge.

The bridge accepts authenticated JSON requests from its own origin and checks the expected host. State-dependent actions use short-lived, single-use tickets. Monitor can read sensitive scene names, source images and device information. Control can alter Program and shared audio. Output control requires a separate launch flag and confirmation. A person with control of an authorized session can exercise its permissions.

## Data

The OBS password stays in the local Python process and OBS configuration. Keep configuration, logs, captures, guest information and real plans outside the project. Inspect exports before sharing. A bundle strips local scene identifiers, but titles and labels can still include private information. Run logs include notes. Screenshots of raw sources can contain areas outside the final crop.

## Reporting

For sensitive issues, use GitHub's private reporting option if available on this repository. Otherwise ask the maintainer for a private contact route in a public issue without posting sensitive details. Include a minimal reproduction using the simulated show and a version or commit. Keep session URLs, credentials, recordings and personal data out of reports.

## Offline tests and exported files

Test mode operates a real OBS connection. Output commands are disabled, and detected output activity blocks further commands. A change from another controller can still take effect between observations. Keep the machine under operator control. The optional per-segment binding stores the profile, collection and scene UUIDs. A digest matches file bytes and provides no proof of authorship. Treat the binding, logs, progress exports and captured stills as local data.
