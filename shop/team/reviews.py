"""Team reviews (task 4): untrusted comments rendered through Django autoescaping."""
from django.template import Context, Template

_TEMPLATE = Template(
    "<ul>{% for r in reviews %}<li><b>{{ r.user.username }}</b>: {{ r.comment }}</li>{% endfor %}</ul>"
)


def render_reviews(reviews):
    """Render the review list as HTML; autoescaping is left enabled."""
    return _TEMPLATE.render(Context({"reviews": reviews}))
