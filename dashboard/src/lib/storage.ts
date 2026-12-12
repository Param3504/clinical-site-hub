import { del, get, set } from "idb-keyval";
import type { Clinic } from "../model/clinic";

const KEY = "clinical-site-hub:draft:v1";

export interface Draft {
  clinic: Clinic;
  stepIndex: number;
  furthest: number;
  hospitalIndex: number;
  completed: string[];
}

export async function loadDraft(): Promise<Draft | undefined> {
  try {
    return await get<Draft>(KEY);
  } catch {
    return undefined;
  }
}

export async function saveDraft(draft: Draft): Promise<boolean> {
  try {
    await set(KEY, draft);
    return true;
  } catch {
    return false;
  }
}

export async function clearDraft(): Promise<void> {
  try {
    await del(KEY);
  } catch {
    return;
  }
}
