"""Studio's dependency contract with the public Comic Sol Engine API."""

from __future__ import annotations

import inspect
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from comic_sol_product import engine_api
from comic_sol_web import engine_gateway


STUDIO_ENGINE_API_NAMES = frozenset(
    {
        "ARCHIVE_SUFFIX",
        "HandoffResultError",
        "InputResourceLimitError",
        "MAX_ENCODED_RASTER_BYTES",
        "MAX_DECODED_PIXELS",
        "MAX_SOURCE_BYTES",
        "MAX_TOTAL_COMPRESSED_BYTES",
        "MAX_WARNING_CHARS",
        "NormalizationSpec",
        "PreparedNormalization",
        "PANEL_CHECK_IDS",
        "PANEL_ID_PATTERN",
        "ProjectLock",
        "ProjectTransaction",
        "REFERENCE_PLAN_PATH",
        "SUBJECTIVE_PAGE_CHECK_IDS",
        "WARNING_LIMIT_MESSAGE",
        "accept_handoff_result",
        "accepted_panel_problem",
        "attempt_id",
        "build_character_identity_check",
        "build_resume_plan",
        "canonical_artifact_bytes",
        "character_consistency_context",
        "cleanup_owned_directory",
        "compose_project",
        "contained_project_path",
        "durable_atomic_write",
        "export_handoff_archive",
        "finalize_project",
        "generation_job_sha256",
        "guarded_export",
        "import_handoff_archive",
        "init_project",
        "inspect_handoff",
        "invalidate_from",
        "invalidate_from_locked",
        "is_excluded_project_path",
        "is_generated_sfx",
        "iter_project_entries",
        "letter_project",
        "loads_bounded_json",
        "plan_and_write_repair_plan",
        "open_path_nofollow",
        "prepare_handoff",
        "prepare_normalization",
        "promote_attempt",
        "publish_page_quality_record",
        "read_contained_bytes",
        "read_bytes_nofollow",
        "read_contained_json",
        "read_project_manifest",
        "record_stage",
        "references_ready",
        "storyboard_panels",
        "transition",
        "utc_now",
        "validate_character_bible",
        "validate_character_identity_check",
        "validate_character_quality_provenance",
        "validate_defect_regions",
        "validate_generation_receipt",
        "validate_handoff_manifest",
        "validate_handoff_raster",
        "validate_identity_pack",
        "validate_narrative",
        "validate_page_quality",
        "validate_panel_provenance",
        "validate_panel_record",
        "validate_project",
        "validate_quality_checks",
        "validate_story_plan",
        "validate_storyboard",
    }
)


class StudioEngineAPIBindingTests(unittest.TestCase):
    def test_gateway_consumes_the_public_engine_api(self):
        self.assertIs(engine_gateway.engine, engine_api)
        self.assertTrue(STUDIO_ENGINE_API_NAMES <= set(engine_api.__all__))
        for name in STUDIO_ENGINE_API_NAMES:
            with self.subTest(engine_api_name=name):
                self.assertIsNotNone(getattr(engine_api, name))
        source = inspect.getsource(engine_gateway)
        self.assertNotIn("comic_sol_product.cli", source)
        self.assertNotIn("_load_engine_module", source)

    def test_runtime_adapters_use_only_the_public_engine_api(self):
        root = Path(__file__).resolve().parents[1]
        adapters = (
            "comic_sol_web/api/projects.py",
            "comic_sol_web/generation/providers/http.py",
            "comic_sol_web/generation/service.py",
        )
        for relative in adapters:
            with self.subTest(adapter=relative):
                source = (root / relative).read_text(encoding="utf-8")
                self.assertNotIn("comic_sol_product.cli", source)
                self.assertNotIn("_load_engine_module", source)

    def test_normalization_uses_the_public_preflight_contract(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            Image.new("RGB", (8, 6), color=(32, 64, 96)).save(
                project / "source.png", format="PNG"
            )
            spec = engine_api.NormalizationSpec("p01-01", "source.png", (8, 6), "exact")

            prepared = engine_api.prepare_normalization(project, spec)

            self.assertIsInstance(prepared, engine_api.PreparedNormalization)
            self.assertEqual(spec, prepared.spec)
            self.assertTrue(prepared.clean_bytes.startswith(b"\x89PNG\r\n\x1a\n"))
            self.assertTrue(prepared.record_bytes)
            self.assertFalse((project / "panels").exists())


if __name__ == "__main__":
    unittest.main()
