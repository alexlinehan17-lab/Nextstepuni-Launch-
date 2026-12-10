import React, { useRef, useState } from "react";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectSeparator,
  SelectTrigger,
  SelectValue,
} from "../approved-ui-runtime";
import "../approved-ui-runtime.css";
import "../approved-ui-theme.css";
import "./setup-select.css";

interface Props {
  label: string;
  value: string;
  onChange: (value: string) => void;
  options: { value: string; label: string }[];
  placeholder: string;
  disabled?: boolean;
}

export default function SetupSelect({ label, value, onChange, options, placeholder, disabled }: Props) {
  // The menu is portalled out of the set-up, so it takes the trigger's dark scope with it (area 9): in a
  // dark set-up it is dark like its trigger, through the same tokens.
  const scope = useRef<HTMLDivElement>(null);
  const [dark, setDark] = useState(false);
  return (
    <div ref={scope} className="nsu-kobra setup-select-scope">
      <Select
        value={value || null}
        items={options}
        disabled={disabled}
        onOpenChange={open => { if (open) setDark(Boolean(scope.current?.closest(".dark"))); }}
        onValueChange={next => { if (next !== null) onChange(next); }}
      >
        <SelectTrigger className="setup-select-trigger" aria-label={label}>
          <SelectValue placeholder={placeholder} />
        </SelectTrigger>
        <SelectContent className={`setup-select-menu${dark ? " dark" : ""}`} align="start" sideOffset={6} alignItemWithTrigger={false}>
          {options.map(option => (
            <React.Fragment key={option.value}>
              {option.value === "later" && <SelectSeparator />}
              <SelectItem value={option.value}>{option.label}</SelectItem>
            </React.Fragment>
          ))}
        </SelectContent>
      </Select>
    </div>
  );
}
