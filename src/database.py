import logging
from prisma import Prisma

logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self.prisma = Prisma()

    async def create_attempt(self, phone_number, target_url):
        """
        Creates a new registration attempt record.
        """
        try:
            attempt = await self.prisma.registrationattempt.create(
                data={
                    'phoneNumber': phone_number,
                    'targetUrl': target_url,
                    'status': 'PENDING'
                }
            )
            return attempt.id
        except Exception as e:
            logger.error(f"Failed to create DB record: {e}")
            raise

    async def update_attempt(self, attempt_id, status, error_reason=None, gif_url=None):
        """
        Updates an existing attempt with status and evidence.
        """
        try:
            data = {'status': status}
            if error_reason:
                data['errorReason'] = error_reason
            if gif_url:
                data['gifUrl'] = gif_url

            await self.prisma.registrationattempt.update(
                where={'id': attempt_id},
                data=data
            )
        except Exception as e:
            logger.error(f"Failed to update DB record: {e}")
