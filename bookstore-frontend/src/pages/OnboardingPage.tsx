import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";

export const PREFERENCES_KEY = "bookstore.preferences";

const GENRES = [
  "Fantasy",
  "Science Fiction",
  "Mystery",
  "Romance",
  "Classics",
  "Business",
  "Psychology",
  "History",
  "Technology",
  "Cooking",
  "Children",
];

export interface ReadingPreferences {
  genres: string[];
  pace: string;
  mood: string;
}

export function readPreferences(): ReadingPreferences | null {
  const raw = localStorage.getItem(PREFERENCES_KEY);
  if (!raw) {
    return null;
  }
  try {
    return JSON.parse(raw) as ReadingPreferences;
  } catch {
    return null;
  }
}

export default function OnboardingPage() {
  const navigate = useNavigate();
  const [genres, setGenres] = useState<string[]>(["Fantasy"]);
  const [pace, setPace] = useState("Immersive");
  const [mood, setMood] = useState("Adventure");

  function toggleGenre(genre: string) {
    setGenres((current) =>
      current.includes(genre)
        ? current.filter((item) => item !== genre)
        : [...current, genre],
    );
  }

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    localStorage.setItem(
      PREFERENCES_KEY,
      JSON.stringify({ genres, pace, mood }),
    );
    navigate("/");
  }

  return (
    <div className="container onboarding">
      <h1>Find your next book</h1>
      <form onSubmit={handleSubmit} className="preference-form">
        <section>
          <h2>Which types of books do you like?</h2>
          <div className="choice-grid">
            {GENRES.map((genre) => (
              <label
                key={genre}
                className={genres.includes(genre) ? "choice selected" : "choice"}
              >
                <input
                  type="checkbox"
                  checked={genres.includes(genre)}
                  onChange={() => toggleGenre(genre)}
                />
                {genre}
              </label>
            ))}
          </div>
        </section>

        <section className="question-row">
          <label>
            Reading pace
            <select value={pace} onChange={(event) => setPace(event.target.value)}>
              <option>Light</option>
              <option>Immersive</option>
              <option>Challenging</option>
            </select>
          </label>
          <label>
            Current mood
            <select value={mood} onChange={(event) => setMood(event.target.value)}>
              <option>Adventure</option>
              <option>Thoughtful</option>
              <option>Practical</option>
              <option>Comfort</option>
            </select>
          </label>
        </section>

        <button type="submit" disabled={genres.length === 0}>
          Show suggestions
        </button>
      </form>
    </div>
  );
}
