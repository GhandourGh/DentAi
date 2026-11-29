import { useContext, useState, useSyncExternalStore } from 'react';
import { createStore } from '../mock/store.js';
import { Context } from './context.js';
import { UI } from './i18n.js';

/* The only link between the React interface and the mock backend. */
export function DentAiProvider({ children }) {
  const [store] = useState(() => createStore({ lang: 'en' }));
  return <Context.Provider value={store}>{children}</Context.Provider>;
}

export function useDentAi() {
  const store = useContext(Context);
  useSyncExternalStore(store.subscribe, store.getVersion);
  const state = store.getState();
  return { store, state, lang: state.lang, t: UI[state.lang], conv: store.conversation() };
}

/* The same interface label in both languages, for messages sent by a button. */
export const bothLanguages = (key) => ({ en: UI.en[key], fr: UI.fr[key] });
