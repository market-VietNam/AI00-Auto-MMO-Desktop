"""Pure routing decision; does not start a worker or contact cloud."""
def route(*, local_available, cloud_allowed, free_quota_verified, ownership_clear):
    if not ownership_clear:
        return "review"
    if local_available:
        return "local_mock"
    if cloud_allowed and free_quota_verified:
        return "cloud_mock"
    return "queued"
