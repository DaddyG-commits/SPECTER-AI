from urllib.parse import urlsplit


class ScopeError(ValueError):
    pass


def normalize_host(host):
    host = host.strip().lower().rstrip(".")

    try:
        return host.encode("idna").decode("ascii")
    except UnicodeError as exc:
        raise ScopeError("Invalid hostname.") from exc


def validate_url_format(url):
    if not isinstance(url, str) or not url.strip():
        raise ScopeError("URL is required.")

    parsed = urlsplit(url.strip())

    if parsed.scheme not in {"http", "https"}:
        raise ScopeError("Only HTTP and HTTPS are permitted.")

    if not parsed.hostname:
        raise ScopeError("URL must contain a hostname.")

    if parsed.username or parsed.password:
        raise ScopeError("Credentials in URLs are not permitted.")

    if parsed.fragment:
        raise ScopeError("URL fragments are not permitted.")

    try:
        parsed.port
    except ValueError as exc:
        raise ScopeError("Invalid port.") from exc

    return parsed


def host_matches(host, allowed_host):
    host = normalize_host(host)
    allowed_host = normalize_host(allowed_host)

    return (
        host == allowed_host
        or host.endswith("." + allowed_host)
    )


def validate_target(url, engagement):
    parsed = validate_url_format(url)

    targets = engagement.get("targets", [])

    if not targets:
        raise ScopeError("Engagement has no targets.")

    allowed = False

    for target in targets:
        target_parsed = validate_url_format(target)

        if not host_matches(
            parsed.hostname,
            target_parsed.hostname
        ):
            continue

        if parsed.port != target_parsed.port:
            # If ports differ, check whether both are
            # using the default port for their scheme.
            source_port = parsed.port or (
                443 if parsed.scheme == "https" else 80
            )

            target_port = target_parsed.port or (
                443 if target_parsed.scheme == "https" else 80
            )

            if source_port != target_port:
                continue

        allowed = True
        break

    if not allowed:
        raise ScopeError(
            f"Target is outside the engagement scope: {url}"
        )

    exclusions = engagement.get("excluded_hosts", [])

    for excluded in exclusions:
        if host_matches(parsed.hostname, excluded):
            raise ScopeError(
                f"Target matches an excluded host: {parsed.hostname}"
            )

    return True
