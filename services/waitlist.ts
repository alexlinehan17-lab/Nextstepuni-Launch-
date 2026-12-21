import { getFunctions, httpsCallable } from 'firebase/functions';
import app from '../firebase';

const submit = httpsCallable<{ email: string }, { ok: true }>(getFunctions(app), 'joinWaitlist', {
  timeout: 15000,
});

export async function joinWaitlist(email: string) {
  const { data } = await submit({ email: email.trim() });
  if (data?.ok !== true) throw new Error('No confirmation received');
}
