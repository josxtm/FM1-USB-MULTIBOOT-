"""Read-only verification that declared changes reached project branches."""
import json
import os
import re
from functools import lru_cache
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlparse
from urllib.request import Request, urlopen

from .registry import SHA, matches, require
from .router import SECTIONS
from .validator import change_reference


def github_get(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "FM1-CHOCOR",
               "X-GitHub-Api-Version": "2022-11-28"}
    if token := os.environ.get("GH_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    try:
        with urlopen(Request("https://api.github.com" + path, headers=headers), timeout=15) as response:
            return json.load(response)
    except HTTPError as exc:
        raise ValueError(f"GitHub devolvió HTTP {exc.code} para {path}") from None
    except (URLError, TimeoutError, ValueError):
        raise ValueError(f"No se pudo consultar GitHub para {path}") from None


def integrated_claims(inputs, state):
    for section in SECTIONS:
        for row in inputs[section]:
            for project, status in sorted(row["integration_status"].items()):
                if status == "integrated":
                    yield {"project": project, "reference": row["integration_reference"],
                           "module": row["module"], "batch": row["batch"],
                           "record": row.get("name", row.get("firmware")), "goal": row.get("goal")}
    for project, events in state["projects"].items():
        for event in events:
            if event["kind"] == "integrated":
                yield {"project": project, "reference": event["reference"],
                       "module": event["module"], "event_id": event["event_id"]}


def verify_integrations(claims, inventory, repository, get=github_get):
    require(isinstance(repository, str) and re.fullmatch(r"[\w.-]+/[\w.-]+", repository, re.ASCII),
            "Repositorio inválido en PROJECTS.json")
    repo_path = f"/repos/{repository}"

    @lru_cache(maxsize=None)
    def query(path):
        try:
            result = get(repo_path + path)
            require(isinstance(result, dict), f"Respuesta de GitHub inválida para {path}")
            return result, None
        except ValueError as exc:
            return None, str(exc)

    def read(path):
        result, error = query(path)
        require(error is None, error)
        return result

    def resolve(reference, branch):
        require(change_reference(reference), "Referencia de integración inválida")
        owner, repo, kind, change = urlparse(reference).path.strip("/").split("/")
        require(f"{owner}/{repo}".casefold() == repository.casefold(),
                "La referencia pertenece a otro repositorio")
        if kind == "commit":
            return change
        pr = read(f"/pulls/{int(change)}")
        require(pr.get("merged") is True, "La PR no está fusionada")
        base = pr.get("base")
        require(isinstance(base, dict) and base.get("ref") == branch,
                "La PR se fusionó en otra rama")
        commit = pr.get("merge_commit_sha")
        require(matches(SHA, commit), "La PR carece de SHA de fusión verificable")
        return commit

    results = []
    for claim in claims:
        branch = inventory.get(claim["project"], {}).get("branch")
        result = {**claim, "branch": branch, "status": "unverified"}
        try:
            require(isinstance(branch, str) and branch, "El proyecto carece de rama en el inventario")
            commit = resolve(claim["reference"], branch)
            result["commit"] = commit
            ref = read(f"/git/ref/heads/{quote(branch, safe='/')}")
            obj = ref.get("object")
            require(isinstance(obj, dict) and obj.get("type") == "commit"
                    and matches(SHA, obj.get("sha")), "GitHub no devolvió el SHA de la rama")
            head = obj["sha"]
            result["branch_head"] = head
            comparison = read(f"/compare/{commit}...{head}")
            ancestor = comparison.get("merge_base_commit")
            require(comparison.get("status") in ("ahead", "identical") and isinstance(ancestor, dict)
                    and ancestor.get("sha") == commit, "El commit no forma parte del historial de la rama")
            result["status"] = "verified"
        except ValueError as exc:
            result["reason"] = str(exc)
        results.append(result)
    return {"schema": 1, "repository": repository, "claims": results}
