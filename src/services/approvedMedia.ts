import { existsSync } from 'node:fs';
import { join } from 'node:path';

// These files are provided before the static build, not tracked in Git.
export function approvedMedia(...names: string[]): string | undefined {
  for (const name of names) {
    const path = 'images/approved/' + name;
    if (existsSync(join(process.cwd(), 'public', path))) {
      return import.meta.env.BASE_URL + path;
    }
  }
  return undefined;
}
