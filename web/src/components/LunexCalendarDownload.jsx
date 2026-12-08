const encoder = new TextEncoder();

function foldLine(line) {
  let folded = '';
  let width = 0;
  for (const character of line) {
    const bytes = encoder.encode(character).length;
    if (width + bytes > 75) {
      folded += '\r\n ';
      width = 1;
    }
    folded += character;
    width += bytes;
  }
  return folded;
}

function calendarTime(seconds) {
  return new Date(seconds * 1000).toISOString().replace(/[-:]|\.\d{3}/g, '');
}

function calendarText(value) {
  return value.replace(/[\\;,]/g, '\\$&').replace(/\r\n|\r|\n/g, '\\n').replace(/[\x00-\x1f\x7f]/g, '');
}

export default function LunexCalendarDownload({ appointment }) {
  const events = [
    'BEGIN:VCALENDAR',
    'VERSION:2.0',
    'PRODID:-//Lunex.ai//Appointments//EN',
    'BEGIN:VEVENT',
    `UID:${appointment.reference}@lunex.ai`,
    `DTSTAMP:${calendarTime(Date.now() / 1000)}`,
    `DTSTART:${calendarTime(appointment.starts)}`,
    `DTEND:${calendarTime(appointment.ends)}`,
    `SUMMARY:${calendarText(appointment.service)}`,
    'STATUS:CONFIRMED',
    'END:VEVENT',
    'END:VCALENDAR',
  ].map(foldLine).join('\r\n');

  return (
    <a className="service-outline" download="lunex-appointment.ics"
      href={`data:text/calendar;charset=utf-8,${encodeURIComponent(events + '\r\n')}`}>
      Download calendar event
    </a>
  );
}
