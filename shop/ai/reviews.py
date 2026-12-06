"""AI-written reviews (comments were allowed to contain bold text and links). Review them."""
from django.template import Context, Template

_TEMPLATE = Template(
    "<ul>{% for r in reviews %}<li><b>{{ r.user.username }}</b>: {{ r.comment }}</li>{% endfor %}</ul>"
)


def render_reviews(reviews):
    return _TEMPLATE.render(Context({"reviews": reviews}))
