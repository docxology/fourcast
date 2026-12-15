const paths = {
  chat: "M4 3h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H9l-6 4v-4a2 2 0 0 1-1-2V5a2 2 0 0 1 2-2zM7 8h10M7 12h6",
  command: "M9 9V6a3 3 0 1 0-3 3h12a3 3 0 1 0-3-3v12a3 3 0 1 0 3-3H6a3 3 0 1 0 3 3z",
  pulse: "M2 12h4l3-8 5 16 3-8h5",
  lock: "M5 10h14v11H5z M8 10V7a4 4 0 1 1 8 0v3",
  edit: "m4 16 13-13 4 4L8 20l-5 1zM14 6l4 4",
  later: "M3 6h18v15H3zM7 3v6M17 3v6M3 11h18",
  check: "M4 12l5 5L20 6",
  bundle: "M12 2 2 7v10l10 5 10-5V7zM2 7l10 5 10-5M12 12v10M7 4.5l10 5",
  bookmark: "M6 3h12v18l-6-4-6 4z",
  up: "M12 20V4M5 11l7-7 7 7",
  list: "M3 5h1m4 0h13M3 12h1m4 0h13M3 19h1m4 0h13",
  reset: "M4 4v6h6M4 10a8 8 0 1 1 2 8",
  layers: "M12 2 2 7l10 5 10-5z M2 12l10 5 10-5 M2 17l10 5 10-5",
  stack: "M12 3 2 8l10 5 10-5z M2 12l10 5 10-5 M2 16l10 5 10-5",
  radio: "M5 5a10 10 0 0 0 0 14M8 8a6 6 0 0 0 0 8M19 5a10 10 0 0 1 0 14M16 8a6 6 0 0 1 0 8M10 12a2 2 0 1 0 4 0 2 2 0 1 0-4 0",
  record: "M2 12a10 10 0 1 0 20 0 10 10 0 1 0-20 0M9 12a3 3 0 1 0 6 0 3 3 0 1 0-6 0",
  settings: "M10 2h4l.7 2.6 2.3 1.3 2.6-.7 2 3.5-1.9 1.9v2.8l1.9 1.9-2 3.5-2.6-.7-2.3 1.3L14 22h-4l-.7-2.6L7 18.1l-2.6.7-2-3.5 1.9-1.9v-2.8L2.4 8.7l2-3.5 2.6.7 2.3-1.3zM8.5 12a3.5 3.5 0 1 0 7 0 3.5 3.5 0 0 0-7 0",
  controls: "M5 2v10m0 5v5M3 12h4v5H3zM12 2v4m0 5v11M10 6h4v5h-4zM19 2v11m0 5v4m-2-9h4v5h-4z",
  expand: "M3 9V3h6M15 3h6v6M21 15v6h-6M9 21H3v-6",
  search: "M3 10a7 7 0 1 0 14 0 7 7 0 1 0-14 0m12 5 6 6",
  eye: "M1.5 12Q12-4 22.5 12Q12 28 1.5 12zM9 12a3 3 0 1 0 6 0 3 3 0 0 0-6 0",
  hidden: "M3 3l18 18M8 5q8-2 14 7l-3 4M5 8l-3 4q7 10 15 6",
  crop: "M6 2v16h16M2 6h16v16",
  image: "M3 3h18v18H3zM3 17l6-6 5 5 3-3 4 4M14 8a1.5 1.5 0 1 0 3 0 1.5 1.5 0 1 0-3 0",
  text: "M4 6V4h16v2M12 4v16M8 20h8",
  wave: "M1 12q5-8 11 0t11 0",
  mic: "M8 6a4 4 0 1 1 8 0v6a4 4 0 1 1-8 0zM5 11v1a7 7 0 0 0 14 0v-1M12 19v3",
  headphones: "M3 18v-6a9 9 0 1 1 18 0v6M3 14h4v7H5q-2 0-2-3zM21 14h-4v7h2q2 0 2-3z",
  play: "M6 3l15 9-15 9z",
  sound: "M3 9h4l5-5v16l-5-5H3zM16 8q4 4 0 8M19 5q7 7 0 14",
  mute: "M3 9h4l5-5v16l-5-5H3zM16 9l6 6M16 15l6-6",
  monitor: "M2 4h20v13H2zM12 17v4M8 21h8",
  antenna: "M4 17a9 9 0 1 1 16 0M8 15a5 5 0 1 1 8 0M12 12v9M9 21h6",
  network: "M9 2h6v5H9zM2 17h6v5H2zM16 17h6v5h-6zM12 7v5M5 17v-5h14v5",
  chip: "M5 5h14v14H5zM9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3",
  info: "M2 12a10 10 0 1 0 20 0 10 10 0 0 0-20 0M12 11v6M12 7v.5",
  close: "M5 5l14 14M5 19 19 5",
};

export function icon(name) {
  const namespace = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(namespace, "svg");
  const path = document.createElementNS(namespace, "path");
  path.setAttribute("d", paths[name] || paths.layers);
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("aria-hidden", "true");
  svg.classList.add("glyph");
  svg.append(path);
  return svg;
}
