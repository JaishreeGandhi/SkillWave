from __future__ import annotations

import json
import re
from collections import Counter
from io import BytesIO
from typing import Iterable

from flask import Blueprint, jsonify, request
from pypdf import PdfReader

from app.models import Job

syllabus_bp = Blueprint('syllabus', __name__)

CORE_TREND_SKILLS = [
    'python',
    'sql',
    'machine learning',
    'deep learning',
    'data analysis',
    'statistics',
    'aws',
    'docker',
    'kubernetes',
    'react',
    'javascript',
    'git',
    'github',
    'linux',
    'system design',
    'cloud computing',
    'mlops',
    'artificial intelligence',
    'generative ai',
    'prompt engineering',
    'api development',
    'deployment',
    'testing',
    'debugging',
    'database management',
    'communication',
    'problem solving',
]

SEMESTER_RECOMMENDATIONS = {
    '6': [
        'Cloud deployment workflows',
        'MLOps basics',
        'Git/GitHub collaboration',
        'Containerization with Docker',
        'System design fundamentals',
        'Generative AI basics',
    ],
    '7': [
        'Advanced cloud architecture',
        'DevOps pipelines',
        'Applied AI project delivery',
    ],
}


def normalize_text(value: str) -> str:
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9+#.\- ]+', ' ', value.lower())).strip()


def extract_pdf_text(file_storage) -> tuple[str, int]:
    file_storage.stream.seek(0)
    pdf_reader = PdfReader(BytesIO(file_storage.read()))
    extracted_pages: list[str] = []

    for page in pdf_reader.pages:
        try:
            extracted_pages.append(page.extract_text() or '')
        except Exception:
            extracted_pages.append('')

    return '\n'.join(extracted_pages).strip(), len(pdf_reader.pages)


def build_market_skills(limit: int = 20) -> list[str]:
    jobs = Job.query.all()
    all_skills: list[str] = []

    for job in jobs:
        all_skills.extend(job.extracted_skills or [])

    if all_skills:
        counts = Counter(skill.strip().lower() for skill in all_skills if skill)
        ranked_skills = [skill for skill, _ in counts.most_common(limit)]
    else:
        ranked_skills = []

    combined = []
    for skill in CORE_TREND_SKILLS + ranked_skills:
        cleaned = skill.strip().lower()
        if cleaned and cleaned not in combined:
            combined.append(cleaned)

    return combined[: max(limit, 20)]


def extract_topics_from_text(text: str, library: Iterable[str]) -> list[str]:
    normalized = normalize_text(text)
    detected: list[str] = []

    for term in library:
        normalized_term = normalize_text(term)
        if not normalized_term:
            continue
        if normalized_term in normalized and term not in detected:
            detected.append(term)

    return detected


@syllabus_bp.route('/analyze', methods=['POST'])
def analyze_syllabus_pdf():
    files = request.files.getlist('files') or request.files.getlist('file')

    if not files:
        return jsonify({'message': 'Please upload at least one syllabus PDF file.'}), 400

    program = request.form.get('program', 'BTech CSE AI')
    semester = request.form.get('semester', '6')

    raw_subjects = request.form.get('subjects', '')
    subject_names = [subject.strip() for subject in raw_subjects.split(',') if subject.strip()]

    raw_profile_items = request.form.get('profile_items', '[]')
    try:
        profile_items = json.loads(raw_profile_items) if raw_profile_items else []
    except json.JSONDecodeError:
        profile_items = []

    profile_items = [str(item).strip().lower() for item in profile_items if str(item).strip()]

    market_skills = build_market_skills()
    syllabus_topics: list[str] = []
    subject_results = []

    for index, uploaded_file in enumerate(files):
        pdf_text, page_count = extract_pdf_text(uploaded_file)
        if not pdf_text:
            subject_results.append(
                {
                    'file_name': uploaded_file.filename,
                    'page_count': page_count,
                    'detected_topics': [],
                    'note': 'No text could be extracted. The file may be scanned or image-based.',
                }
            )
            continue

        detected_topics = extract_topics_from_text(pdf_text, market_skills + CORE_TREND_SKILLS)
        syllabus_topics.extend(detected_topics)

        subject_label = subject_names[index] if index < len(subject_names) else uploaded_file.filename
        subject_results.append(
            {
                'file_name': uploaded_file.filename,
                'subject_name': subject_label,
                'page_count': page_count,
                'detected_topics': detected_topics,
                'text_preview': pdf_text[:500],
            }
        )

    combined_profile_topics = set(syllabus_topics)
    combined_profile_topics.update(profile_items)

    matched_market_topics = [topic for topic in market_skills if topic in combined_profile_topics]
    missing_market_topics = [topic for topic in market_skills if topic not in combined_profile_topics]

    recommended_semester_topics = SEMESTER_RECOMMENDATIONS.get(str(semester), SEMESTER_RECOMMENDATIONS['6'])
    recommended_focus = [topic for topic in recommended_semester_topics if normalize_text(topic) not in combined_profile_topics]

    syllabus_coverage = round((len(matched_market_topics) / len(market_skills) * 100) if market_skills else 0, 1)
    overall_gap_score = round(100 - syllabus_coverage, 1)

    response = {
        'program': program,
        'semester': semester,
        'uploaded_files': len(files),
        'market_skill_pool': market_skills[:20],
        'subject_results': subject_results,
        'detected_topics': sorted(set(syllabus_topics)),
        'profile_topics': sorted(set(profile_items)),
        'matched_market_topics': matched_market_topics[:20],
        'missing_market_topics': missing_market_topics[:20],
        'recommended_focus': recommended_focus[:10],
        'syllabus_coverage_percentage': syllabus_coverage,
        'gap_score': overall_gap_score,
        'summary': {
            'matched_count': len(matched_market_topics),
            'missing_count': len(missing_market_topics),
            'profile_bonus_topics': len(profile_items),
        },
        'message': 'Syllabus analysis completed successfully.',
    }

    return jsonify(response), 200
