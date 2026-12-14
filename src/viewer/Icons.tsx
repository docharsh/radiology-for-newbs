// Small line icons for the tool rail, drawn for ReadRoom. 20 by 20, stroke in the text colour.
const P: Record<string, string> = {
  StackScroll: 'M6 4h8M5 7.5h10M4 11h12M5 14.5h10M6 18h8',
  WindowLevel: 'M10 3a7 7 0 1 0 0 14zM10 3a7 7 0 0 1 0 14',
  Zoom: 'M8.5 3.5a5 5 0 1 1 0 10a5 5 0 0 1 0-10zM12.2 12.2L17 17M6.5 8.5h4M8.5 6.5v4',
  Pan: 'M10 2.5v15M2.5 10h15M10 2.5l-2.2 2.2M10 2.5l2.2 2.2M10 17.5l-2.2-2.2M10 17.5l2.2-2.2M2.5 10l2.2-2.2M2.5 10l2.2 2.2M17.5 10l-2.2-2.2M17.5 10l-2.2 2.2',
  Length: 'M3 15L15 3M3 15l1.5 1.5M15 3l1.5 1.5M6 12l1.2 1.2M9 9l1.2 1.2M12 6l1.2 1.2',
  Bidirectional: 'M3 10h14M10 4v12M3 10l2-1.6M3 10l2 1.6M17 10l-2-1.6M17 10l-2 1.6',
  Angle: 'M3 16h14M3 16L13 4M8 16a5 5 0 0 0-1.6-3.7',
  CobbAngle: 'M3 5l14 3M3 16l14-4M7 5.8v4M13 7.1v3.6',
  Probe: 'M10 2.5v4M10 13.5v4M2.5 10h4M13.5 10h4M10 8.5a1.5 1.5 0 1 1 0 3a1.5 1.5 0 0 1 0-3z',
  EllipticalROI: 'M10 4.5c4.1 0 7 2.5 7 5.5s-2.9 5.5-7 5.5S3 13 3 10s2.9-5.5 7-5.5z',
  ArrowAnnotate: 'M4 16L15 5M15 5H9M15 5v6',
  Magnify: 'M8 3a5 5 0 1 1 0 10A5 5 0 0 1 8 3zM11.6 11.6L17 17M8 5.5a2.5 2.5 0 0 1 2.5 2.5',
  Crosshairs: 'M10 2.5v15M2.5 10h15M10 6.5a3.5 3.5 0 1 1 0 7a3.5 3.5 0 0 1 0-7z',
  Triangulate: 'M3 4h6v12H3zM11 4h6v12h-6zM14 7v6M11 10h6M6 10h0',
  Invert: 'M10 3a7 7 0 1 1 0 14a7 7 0 0 1 0-14zM10 3v14M10 6h3M10 9.5h5M10 13h4',
  FlipSide: 'M10 2.5v15M8 5L3 15h5zM12 5l5 10h-5z',
  FlipUp: 'M2.5 10h15M5 8L15 3v5zM5 12l10 5v-5z',
  Rotate: 'M16 10a6 6 0 1 1-2-4.5M16 3v4h-4',
  Reset: 'M4 10a6 6 0 1 0 2-4.5M4 3v4h4',
  Clear: 'M4 6h12M8 6V4h4v2M6 6l.8 10.5h6.4L14 6M8.7 9v5M11.3 9v5',
};
export function ToolIcon({ name }: { name: string }) {
  const d = P[name];
  return d ? <svg className="ico" viewBox="0 0 20 20" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"><path d={d} /></svg> : null;
}
