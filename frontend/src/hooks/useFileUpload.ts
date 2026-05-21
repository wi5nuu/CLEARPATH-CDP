import { useState } from 'react';

export function useFileUpload() {
  const [progress, setProgress] = useState(0);
  return { progress, setProgress };
}
