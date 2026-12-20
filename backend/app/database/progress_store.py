
import json
from sqlalchemy import text

from app.database.database import SessionLocal


class ProgressStore:
    """Persistent PostgreSQL storage for SignSync learner data."""

    @staticmethod
    def load_profiles():
        with SessionLocal() as db:
            rows = db.execute(text("""
                SELECT lp.user_id, lp.profile_data
                FROM learner_profiles lp
                JOIN users u ON u.id = lp.user_id
                WHERE u.role = 'learner'
            """)).mappings().all()

            return {
                str(row["user_id"]): row["profile_data"]
                for row in rows
            }

    @staticmethod
    def save_profiles(profiles):
        with SessionLocal.begin() as db:
            for student_id, profile in profiles.items():
                try:
                    user_id = int(student_id)
                except (TypeError, ValueError):
                    continue

                result = db.execute(text("""
                    INSERT INTO learner_profiles
                        (user_id, profile_data, updated_at)
                    SELECT
                        u.id, CAST(:profile AS JSONB), NOW()
                    FROM users u
                    WHERE u.id = :user_id
                      AND u.role = 'learner'
                    ON CONFLICT (user_id)
                    DO UPDATE SET
                        profile_data = EXCLUDED.profile_data,
                        updated_at = NOW()
                """), {
                    "user_id": user_id,
                    "profile": json.dumps(profile)
                })

                if result.rowcount == 0:
                    print(
                        f"Skipped profile for non-learner ID: {user_id}"
                    )

    @staticmethod
    def load_assessments():
        with SessionLocal() as db:
            rows = db.execute(text("""
                SELECT ah.assessment_data
                FROM assessment_history ah
                JOIN users u ON u.id = ah.user_id
                WHERE u.role = 'learner'
                ORDER BY ah.created_at ASC
            """)).scalars().all()

            return list(rows)

    @staticmethod
    def save_assessment(record):
        try:
            user_id = int(record["student_id"])
        except (KeyError, TypeError, ValueError):
            raise ValueError(
                "Assessment must belong to a valid learner account."
            )

        timestamp = (
            record.get("timestamp")
            or record.get("saved_at")
        )

        with SessionLocal.begin() as db:
            result = db.execute(text("""
                INSERT INTO assessment_history
                    (
                        assessment_id,
                        user_id,
                        session_id,
                        assessment_data,
                        created_at
                    )
                SELECT
                    :assessment_id,
                    u.id,
                    :session_id,
                    CAST(:data AS JSONB),
                    COALESCE(
                        CAST(NULLIF(:created_at, '') AS TIMESTAMPTZ),
                        NOW()
                    )
                FROM users u
                WHERE u.id = :user_id
                  AND u.role = 'learner'
                ON CONFLICT (assessment_id) DO NOTHING
            """), {
                "assessment_id": str(record["assessment_id"]),
                "user_id": user_id,
                "session_id": record.get("session_id"),
                "data": json.dumps(record),
                "created_at": str(timestamp) if timestamp else None
            })

            if result.rowcount == 0:
                existing = db.execute(text("""
                    SELECT user_id
                    FROM assessment_history
                    WHERE assessment_id = :assessment_id
                """), {
                    "assessment_id": str(record["assessment_id"])
                }).scalar()

                if existing == user_id:
                    return False

                raise ValueError(
                    "Assessment was not saved. "
                    "Check the learner account and assessment ID."
                )
            return True

    @staticmethod
    def load_certificates():
        with SessionLocal() as db:
            rows = db.execute(text("""
                SELECT c.certificate_id, c.certificate_data
                FROM certificates c
                JOIN users u ON u.id = c.user_id
                WHERE u.role = 'learner'
            """)).all()

            return {
                row[0]: row[1]
                for row in rows
            }

    @staticmethod
    def save_certificate(certificate):
        try:
            user_id = int(certificate["student_id"])
        except (KeyError, TypeError, ValueError):
            raise ValueError(
                "Certificate must belong to a valid learner account."
            )

        certificate_id = str(certificate["certificate_id"])
        issued_at = certificate.get("issued_at")

        with SessionLocal.begin() as db:
            result = db.execute(text("""
                INSERT INTO certificates
                    (
                        certificate_id,
                        user_id,
                        certificate_data,
                        created_at
                    )
                SELECT
                    :certificate_id,
                    u.id,
                    CAST(:data AS JSONB),
                    COALESCE(
                        CAST(NULLIF(:created_at, '') AS TIMESTAMPTZ),
                        NOW()
                    )
                FROM users u
                WHERE u.id = :user_id
                  AND u.role = 'learner'
                ON CONFLICT (certificate_id)
                DO UPDATE SET
                    certificate_data = EXCLUDED.certificate_data,
                    created_at = EXCLUDED.created_at
                WHERE certificates.user_id = EXCLUDED.user_id
            """), {
                "certificate_id": certificate_id,
                "user_id": user_id,
                "data": json.dumps(certificate),
                "created_at": str(issued_at) if issued_at else None
            })

            if result.rowcount == 0:
                raise ValueError(
                    "Certificate was not saved. "
                    "Check its owner and certificate ID."
                )

    @staticmethod
    def get_certificate(certificate_id):
        with SessionLocal() as db:
            return db.execute(text("""
                SELECT certificate_data
                FROM certificates
                WHERE certificate_id = :certificate_id
            """), {
                "certificate_id": str(certificate_id)
            }).scalar()

    @staticmethod
    def get_all_certificates():
        return ProgressStore.load_certificates()
    
    @staticmethod
    def delete_profile(student_id):
        try:
            user_id = int(student_id)
        except (TypeError, ValueError):
            return False

        with SessionLocal.begin() as db:
            result = db.execute(text("""
                DELETE FROM learner_profiles
                WHERE user_id = :user_id
                  AND EXISTS (
                      SELECT 1
                      FROM users
                      WHERE users.id = :user_id
                        AND users.role = 'learner'
                  )
            """), {
                "user_id": user_id
            })

            return result.rowcount > 0
