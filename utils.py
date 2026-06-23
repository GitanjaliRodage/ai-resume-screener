from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import PyPDF2

def extract_text_from_pdf(file):
    reader = PyPDF2.PdfReader(file)

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text

    return text


def extract_skills(text):
    found_skills = []

    with open("data/skills.csv", "r") as file:
        skills = file.read().splitlines()

    text = text.lower()

    for skill in skills:
        if skill.lower() in text:
            found_skills.append(skill)

    return sorted(list(set(found_skills)))


def calculate_ats_score(resume_text, job_text):

    try:
        documents = [resume_text, job_text]

        tfidf = TfidfVectorizer()

        matrix = tfidf.fit_transform(documents)

        similarity = cosine_similarity(
            matrix[0:1],
            matrix[1:2]
        )[0][0]

        return round(similarity * 100, 2)

    except Exception as e:
        print("ATS Error:", e)
        return 0