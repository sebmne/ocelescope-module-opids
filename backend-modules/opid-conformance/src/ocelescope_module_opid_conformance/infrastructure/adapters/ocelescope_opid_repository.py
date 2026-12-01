from ocelescope_backend.app.internal.exceptions import NotFound
from ocelescope_backend.app.internal.session import Session

from ocelescope_module_opid_conformance.domain.exceptions import UnknownOPID
from ocelescope_module_opid_conformance.domain.models.opid import OPID, OPIDSummary
from ocelescope_module_opid_conformance.infrastructure.opid_resource import OPIDResource


class OcelescopeOPIDRepository:
    """OPIDs kept as Ocelescope resources of the session: the host lists, shows, exports
    and imports them like any other resource."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, opid: OPID, name: str) -> OPIDSummary:
        resource = OPIDResource.from_opid(opid)
        opid_id = self._session.add_resource(resource, name=name)
        return OPIDSummary.of(opid_id, name, opid)

    def replace(self, opid_id: str, opid: OPID, name: str) -> OPIDSummary:
        # The host has no update of a resource: the stored one's file gets the new OPID, and
        # renaming it tells the frontend that the resources changed.
        self._check(opid_id)
        OPIDResource.from_opid(opid).dump(self._session.get_resource(opid_id).path)
        self._session.rename_resource(opid_id, name)
        return OPIDSummary.of(opid_id, name, opid)

    def get(self, opid_id: str) -> tuple[str, OPID]:
        name = self._check(opid_id)
        return name, self._session.load_resource(opid_id, OPIDResource).to_opid()

    def _check(self, opid_id: str) -> str:
        """The stored OPID's name; raises UnknownOPID if there is none with this id."""
        try:
            stored = self._session.get_resource(opid_id)
        except NotFound as error:
            raise UnknownOPID(opid_id) from error
        if stored.schema_hash != OPIDResource.get_schema_hash():
            raise UnknownOPID(opid_id)
        return stored.name

    def list(self) -> tuple[OPIDSummary, ...]:
        return tuple(
            OPIDSummary.of(resource.id, resource.name, self.get(resource.id)[1])
            for resource in self._session.list_resources()
            if resource.schema_hash == OPIDResource.get_schema_hash()
        )
