"""Lettered appendices, in the order used by the department reference report."""

from assignify_report_content import (
    add_deployment,
    add_glossary,
    add_traceability,
    add_user_guide,
)
from assignify_report_depth import (
    add_closing_note,
    add_data_dictionary,
    add_error_catalogue,
    add_module_design,
    add_operational_limits,
    add_security,
    add_srs_relation,
    add_test_catalogue,
    add_walkthrough,
)
from assignify_report_more import (
    add_acceptance,
    add_comparison,
    add_gradebook_notes,
    add_outline_note,
    add_quality,
    add_request_path,
    add_risks,
    add_screen_guide,
    add_source_map,
)
from assignify_report_week import (
    add_authorship,
    add_examiner_questions,
    add_sample_rows,
    add_week_class,
)


def add_lettered_appendices(h1, h2, p, bullet, table):
    h1("Appendix A. Operation and supporting evidence")
    add_traceability(h2, p, bullet, table)
    add_walkthrough(h2, p, bullet, table)
    add_acceptance(h2, p, bullet, table)
    add_week_class(h2, p, bullet, table)
    add_sample_rows(h2, p, bullet, table)

    h1("Appendix B. Data dictionary")
    add_data_dictionary(h2, p, bullet, table)
    add_glossary(h2, p, bullet, table)

    h1("Appendix C. Test evidence")
    add_test_catalogue(h2, p, bullet, table)
    add_error_catalogue(h2, p, bullet, table)
    add_gradebook_notes(h2, p, bullet, table)

    h1("Appendix D. Deployment and user guide")
    add_deployment(h2, p, bullet, table)
    add_user_guide(h2, p, bullet, table)
    add_screen_guide(h2, p, bullet, table)
    add_operational_limits(h2, p, bullet, table)

    h1("Appendix E. Source index")
    add_source_map(h2, p, bullet, table)
    add_srs_relation(h2, p, bullet, table)
    add_request_path(h2, p, bullet, table)
    add_authorship(h2, p, bullet, table)

    h1("Appendix F. Further design notes")
    add_module_design(h2, p, bullet, table)
    add_security(h2, p, bullet, table)
    add_comparison(h2, p, bullet, table)
    add_quality(h2, p, bullet, table)
    add_risks(h2, p, bullet, table)
    add_outline_note(h2, p, bullet, table)
    add_examiner_questions(h2, p, bullet, table)
    add_closing_note(h2, p, bullet, table)
