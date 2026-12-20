from app.database.progress_store import ProgressStore


class CertificateDatabase:

    def load(self):
        return ProgressStore.load_certificates()

    def save(self, data):
        for certificate in data.values():
            ProgressStore.save_certificate(certificate)

    def add_certificate(self, certificate):
        ProgressStore.save_certificate(certificate)

    def get_certificate(self, certificate_id):
        return ProgressStore.get_certificate(certificate_id)

    def get_all_certificates(self):
        return ProgressStore.get_all_certificates()