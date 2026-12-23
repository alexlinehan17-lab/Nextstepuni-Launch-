import React, { useState } from 'react';
import { LockKeyhole } from 'lucide-react';
import Avatar from '../../Avatar';
import {
  DropdownMenu, DropdownMenuTrigger, DropdownMenuContent, DropdownMenuGroup,
  DropdownMenuLabel, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuSub,
  DropdownMenuSubTrigger, DropdownMenuSubContent, DropdownMenuRadioGroup, DropdownMenuRadioItem,
} from '../../kobra-navigation-runtime';
import { NavigationIcon, type NavigationIconName } from '../../navigation/NavigationIcon';
import { shakeLockedControl } from '../../ui/LockedButton';

const settings = {
  yearplans: ['Year Plans', 'See the year ahead, including your exams and school breaks.'],
  passport: ['Study Passport', 'Keep a record of the modules you’ve completed.'],
  setup: ['Your setup', 'Choose your subjects, levels and study preferences.'],
  account: ['Account', 'Manage your personal details and account settings.'],
  keyboard: ['Keyboard shortcuts', 'See the shortcuts for moving around the app.'],
  language: ['Language', 'Set your preferred language.'],
  help: ['Help', 'Find the app guide, references and feedback form.'],
} satisfies Partial<Record<NavigationIconName, [string, string]>>;

interface DemoAccountProps {
  phone: boolean;
  dark: boolean;
  onTheme: () => void;
  home: string;
}

/** The same account controls as the sidebar, without a real identity or settings writes. */
export default function DemoAccountMenu({ phone, dark, onTheme, home }: DemoAccountProps) {
  const [hint, setHint] = useState('');
  function locked(id: keyof typeof settings) {
    const [label, description] = settings[id];
    return <DropdownMenuItem closeOnClick={false} aria-label={label + ', locked in demo'} data-sound="blocked"
      onClick={event => {
        const lock = event.currentTarget.querySelector('.demoSettingLock');
        if (lock) shakeLockedControl(lock);
        setHint(description + ' Available in the full app.');
      }}>
      <NavigationIcon name={id} />{label}
      <span className="nsu-nav-menu-end demoSettingLock" aria-hidden="true"><LockKeyhole size={15} /></span>
    </DropdownMenuItem>;
  }
  return (
    <DropdownMenu onOpenChange={open => { if (open) setHint(''); }}>
      <DropdownMenuTrigger className={phone ? 'sh-me demoProfile' : 'nsu-nav-account'} aria-label="Open account menu">
        <Avatar seed="star-crew:beanie" alt="" className={phone ? 'sh-me-art' : 'nsu-nav-avatar crew-illustration'} />
        {!phone && <>
          <span className="nsu-nav-account-copy"><span>Alex</span><small>Demo student</small></span>
          <NavigationIcon name="updown" size={16} className="nsu-nav-account-chevron" />
        </>}
      </DropdownMenuTrigger>
      <DropdownMenuContent side={phone ? 'bottom' : 'right'} align="end" sideOffset={phone ? 8 : 22}
        className="nsu-nav-account-menu demoAccount">
        <DropdownMenuGroup>
          <DropdownMenuLabel className="nsu-nav-identity">
            <Avatar seed="star-crew:beanie" alt="" className="nsu-nav-menu-avatar crew-illustration" />
            <span><strong>Alex</strong><small>Demo student · Biology and Maths</small></span>
          </DropdownMenuLabel>
        </DropdownMenuGroup>
        <DropdownMenuSeparator />
        <DropdownMenuGroup>
          {locked('yearplans')}
          {locked('passport')}
          {locked('setup')}
        </DropdownMenuGroup>
        <DropdownMenuSeparator />
        <DropdownMenuGroup>
          {locked('account')}
          {locked('keyboard')}
          {locked('language')}
          <DropdownMenuSub>
            <DropdownMenuSubTrigger><NavigationIcon name="theme" />Theme</DropdownMenuSubTrigger>
            <DropdownMenuSubContent className="nsu-nav-submenu demoThemes">
              <DropdownMenuRadioGroup value={dark ? 'dark' : 'light'} onValueChange={value => {
                if ((value === 'dark') !== dark) onTheme();
              }}>
                <DropdownMenuRadioItem value="light" data-sound="toggleOff">Light</DropdownMenuRadioItem>
                <DropdownMenuRadioItem value="dark" data-sound="toggleOn">Dark</DropdownMenuRadioItem>
              </DropdownMenuRadioGroup>
            </DropdownMenuSubContent>
          </DropdownMenuSub>
          {locked('help')}
        </DropdownMenuGroup>
        {hint && <p className="demoSettingHint" role="status">{hint}</p>}
        <DropdownMenuSeparator />
        <DropdownMenuItem variant="destructive" onClick={() => location.assign(home)}>
          <NavigationIcon name="logout" />Exit demo
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}
