
const API_URL = "https://api.mymemory.translated.net/get";
const MAX_BYTES = 450;

export const languages = [
  { code: "en", name: "English" },
  { code: "hi", name: "Hindi" },
  { code: "es", name: "Spanish" },
  { code: "fr", name: "French" },
  { code: "de", name: "German" },
  { code: "it", name: "Italian" },
  { code: "pt", name: "Portuguese" },
  { code: "ru", name: "Russian" },
  { code: "ja", name: "Japanese" },
  { code: "ko", name: "Korean" },
  { code: "zh-CN", name: "Chinese (Simplified)" },
  { code: "ar", name: "Arabic" },
  { code: "bn", name: "Bengali" },
  { code: "ur", name: "Urdu" },
  { code: "ta", name: "Tamil" },
  { code: "te", name: "Telugu" },
  { code: "mr", name: "Marathi" },
  { code: "gu", name: "Gujarati" },
  { code: "pa", name: "Punjabi" },
  { code: "tr", name: "Turkish" },
  { code: "nl", name: "Dutch" },
  { code: "pl", name: "Polish" },
  { code: "th", name: "Thai" },
  { code: "vi", name: "Vietnamese" },
  { code: "id", name: "Indonesian" },
  { code: "ms", name: "Malay" },
  { code: "fa", name: "Persian" },
  { code: "uk", name: "Ukrainian" },
  { code: "el", name: "Greek" },
  { code: "sv", name: "Swedish" },
  { code: "da", name: "Danish" },
  { code: "fi", name: "Finnish" },
  { code: "no", name: "Norwegian" },
  { code: "he", name: "Hebrew" },
  { code: "cs", name: "Czech" },
  { code: "ro", name: "Romanian" },
  { code: "hu", name: "Hungarian" },
  { code: "sk", name: "Slovak" },
  { code: "bg", name: "Bulgarian" },
  { code: "hr", name: "Croatian" },
  { code: "sr", name: "Serbian" },
  { code: "sl", name: "Slovenian" },
  { code: "et", name: "Estonian" },
  { code: "lv", name: "Latvian" },
  { code: "lt", name: "Lithuanian" },
  { code: "sw", name: "Swahili" },
  { code: "af", name: "Afrikaans" },
  { code: "az", name: "Azerbaijani" },
  { code: "ka", name: "Georgian" },
  { code: "hy", name: "Armenian" },
  { code: "ne", name: "Nepali" },
  { code: "si", name: "Sinhala" },
  { code: "km", name: "Khmer" },
  { code: "lo", name: "Lao" },
  { code: "my", name: "Burmese" },
  { code: "mn", name: "Mongolian" },
];

function getByteLength(text) {
  return new TextEncoder().encode(text).length;
}

function splitIntoChunks(text) {
  const chunks = [];
  let current = "";

  // Split by words while preserving whitespace.
  const parts = text.match(/\S+\s*|\s+/g) || [];

  for (const part of parts) {
    if (getByteLength(part) > MAX_BYTES) {
      if (current) {
        chunks.push(current);
        current = "";
      }

      let wordPart = "";

      for (const character of part) {
        if (getByteLength(wordPart + character) > MAX_BYTES) {
          chunks.push(wordPart);
          wordPart = character;
        } else {
          wordPart += character;
        }
      }

      current = wordPart;
      continue;
    }

    if (getByteLength(current + part) > MAX_BYTES) {
      if (current) chunks.push(current);
      current = part;
    } else {
      current += part;
    }
  }

  if (current) chunks.push(current);

  return chunks;
}

async function translateChunk(text, sourceLanguage, targetLanguage) {
  const params = new URLSearchParams({
    q: text,
    langpair: `${sourceLanguage}|${targetLanguage}`,
  });

  const response = await fetch(`${API_URL}?${params.toString()}`);

  if (!response.ok) {
    throw new Error(`Translation request failed (${response.status}).`);
  }

  const data = await response.json();

  if (data.responseStatus !== 200) {
    throw new Error(
      data.responseDetails || "Translation failed."
    );
  }

  const translatedText = data.responseData?.translatedText;

  if (!translatedText) {
    throw new Error("No translated text received.");
  }

  return translatedText;
}

export const translationService = {
  async translateMessage(
    text,
    sourceLanguage = "en",
    targetLanguage = "hi"
  ) {
    if (!text?.trim()) {
      throw new Error("Message cannot be empty.");
    }

    if (!languages.some((language) => language.code === sourceLanguage)) {
      throw new Error("Invalid source language.");
    }

    if (!languages.some((language) => language.code === targetLanguage)) {
      throw new Error("Invalid target language.");
    }

    if (sourceLanguage === targetLanguage) {
      return { translated_text: text };
    }

    const chunks = splitIntoChunks(text.trim());
    const translatedChunks = [];

    for (const chunk of chunks) {
      const translated = await translateChunk(
        chunk,
        sourceLanguage,
        targetLanguage
      );

      translatedChunks.push(translated);
    }

    return {
      translated_text: translatedChunks.join(""),
    };
  },
};
