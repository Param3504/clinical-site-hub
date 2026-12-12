export interface LabelValue {
  label: string;
  value: string;
}
export function toSiteConfig(clinic: unknown): any;
export function softFrom(hex: string, amount?: number): string;
export function formatAddress(address: unknown): string;
export function timingItems(timings: unknown, options?: { emergencyAvailable?: boolean }): LabelValue[];
export function groupWeekly(weekly: unknown): { open: { days: string; text: string }[]; closed: string };
export function formatTime(value: string): string;
export function rangeLabel(days: string[]): string;
export const WEEK: string[];
export interface ValidationIssue {
  path: string;
  message: string;
  keyword: string;
}
export function createValidator(schema: object): (clinic: unknown) => { valid: boolean; errors: ValidationIssue[] };
