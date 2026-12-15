import requests


class JobMatchError(RuntimeError):
    pass


def match_job(resume_text, job_description, api_key, profile_context=""):
    if not resume_text.strip() or not job_description.strip():
        raise JobMatchError("Resume text and job description are both required.")
    if not api_key.strip():
        raise JobMatchError("Add a Gemini API key to use AI job matching.")

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        "gemini-2.5-flash:generateContent"
    )
    prompt = (
        "Compare this resume with the job description. Return a concise match "
        "score from 0 to 100, the strongest matching skills, and any important "
        "gaps. Do not invent qualifications.\n\n"
        f"PROFILE DETAILS:\n{profile_context}\n\n"
        f"RESUME:\n{resume_text}\n\nJOB DESCRIPTION:\n{job_description}"
    )

    try:
        response = requests.post(
            url,
            headers={"x-goog-api-key": api_key},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=30,
        )
        response.raise_for_status()
        result = response.json()
    except requests.RequestException as error:
        raise JobMatchError(f"Gemini request failed: {error}") from error
    except ValueError as error:
        raise JobMatchError("Gemini returned an invalid response.") from error

    try:
        return result["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (KeyError, IndexError, TypeError) as error:
        raise JobMatchError("Gemini response did not contain a match summary.") from error
