"use client";

import { useCallback } from "react";

export function useSpeak() {
  const speak = useCallback(
    (text: string, priority: "assertive" | "polite" = "assertive") => {
      if (!("speechSynthesis" in window)) {
        console.warn("SpeechSynthesis not supported");
        return;
      }
      if (priority === "assertive") {
        speechSynthesis.cancel();
      }
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.rate = 0.95;
      utterance.pitch = 1.0;
      utterance.lang = "en-US";
      speechSynthesis.speak(utterance);
    },
    []
  );

  const stop = useCallback(() => {
    speechSynthesis.cancel();
  }, []);

  return { speak, stop };
}
