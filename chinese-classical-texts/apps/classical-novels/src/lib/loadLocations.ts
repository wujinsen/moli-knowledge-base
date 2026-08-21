import { getCollection, type CollectionEntry } from 'astro:content';
import locationsIndex from '../data/locations_index.json';
import { snapshotEntries, unionByKey, wrapEntry, type SnapshotIndex } from './contentSnapshot';

export type LocationEntry = CollectionEntry<'locations'>;

function fromSnapshot(book: string): LocationEntry[] {
  const rows = snapshotEntries(locationsIndex as SnapshotIndex<LocationEntry['data']>, book);
  return rows.map((data) => {
    const id = `${data.id}.md`;
    return wrapEntry('locations', id, data) as LocationEntry;
  });
}

/** 某书全部地点；store 无本书时回退 locations_index.json */
export async function loadLocations(book: string): Promise<LocationEntry[]> {
  const snap = fromSnapshot(book);
  try {
    const fromStore = await getCollection('locations');
    if (fromStore.length > 0) {
      const ofBook = fromStore.filter((l) => l.data.book === book);
      return unionByKey(ofBook, snap, (l) => l.data.id);
    }
  } catch {
    /* content store unavailable */
  }
  return snap;
}
