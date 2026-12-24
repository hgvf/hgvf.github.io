// remote.js — records added with the 新增 button live in Firestore until the daily sync
// (.github/workflows/sync_lets_gooooo.yml) copies them into data/. Public read, whitelisted write.
//   lets_weapons/{id} · lets_battles/{id}
//   { json:"<record>", title, revision, updated_at, updated_by }   JSON string: Firestore has no nested arrays

import { onAuth, signInGoogle, signOutUser } from '../../js/reports.js';
import { firebaseConfig } from '../../js/config.js';
import { getApp, getApps, initializeApp } from 'https://www.gstatic.com/firebasejs/10.12.2/firebase-app.js';
import { getFirestore, collection, query, where, getDocs, doc, writeBatch } from 'https://www.gstatic.com/firebasejs/10.12.2/firebase-firestore.js';

export { onAuth, signInGoogle, signOutUser };
const COL = { weapons: 'lets_weapons', battles: 'lets_battles' };
const db = () => getFirestore(getApps().length ? getApp() : initializeApp(firebaseConfig));

export async function list(kind, since) {
  const snap = await getDocs(query(collection(db(), COL[kind]), where('updated_at', '>', since || '')));
  const out = [];
  for (const d of snap.docs) { try { out.push(JSON.parse(d.data().json)); } catch { console.warn('壞掉的紀錄', d.id); } }
  return out;
}

export async function save({ weapons = [], battles = [] }, user) {
  const batch = writeBatch(db()), meta = { updated_at: new Date().toISOString(), updated_by: user.email };
  for (const [kind, recs] of [['weapons', weapons], ['battles', battles]]) for (const r of recs) {
    const json = JSON.stringify(r);
    if (new Blob([json]).size > 900_000) throw new Error(`${r.id} 超過單筆上限 900 KB`);
    batch.set(doc(db(), COL[kind], r.id), { json, title: r.name?.zh || r.title?.zh || r.id, revision: r.revision, ...meta });
  }
  await batch.commit();
}
