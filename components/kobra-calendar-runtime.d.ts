// Declarations for the compiled Kobra calendar (components/kobra-calendar-runtime.js; built by
// scripts/build-kobra-calendar.mjs from the purchased control, which is not in this repository).
// It is loaded only by the admin's key date calendar, so no student downloads it.
import type * as React from 'react';
import type { DayButton, DayPicker } from 'react-day-picker';

export declare function Calendar(props: React.ComponentProps<typeof DayPicker> & {
  buttonVariant?: 'outline' | 'destructive' | 'ghost' | 'link' | 'push' | 'default' | 'secondary';
  layout?: 'default' | 'compact';
}): React.JSX.Element;

export declare function CalendarDayButton(props: React.ComponentProps<typeof DayButton>): React.JSX.Element;
