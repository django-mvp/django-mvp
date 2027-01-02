"""The models the package's tests build on.

They mirror the demo's catalogue models so the tests no longer depend on the
demo application: changing a demo model changes only ``tests/test_demo/``.
"""

from django.db import models
from django.urls import reverse
from modelsearch import index

from mvp.site_settings import SiteSettings


class Category(models.Model):
    """Category model for organizing products."""

    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(
        max_length=50, blank=True, help_text="Icon name (e.g., 'folder', 'tag')"
    )
    color = models.CharField(
        max_length=20, default="primary", help_text="Bootstrap color variant"
    )
    archived = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def __str__(self):
        """Show the category name."""
        return self.name

    def get_absolute_url(self):
        """Link to the category's detail page."""
        return reverse("category-detail", kwargs={"slug": self.slug})


class Product(index.Indexed, models.Model):
    """A catalogue record with a field of most kinds.

    The list, detail and form tests build on it.
    """

    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("published", "Published"),
        ("archived", "Archived"),
    ]

    PRIORITY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("critical", "Critical"),
    ]

    # Basic fields
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, null=True, blank=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        related_name="products",
        null=True,
        blank=True,
    )
    description = models.TextField(null=True, blank=True)

    # Numeric fields
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    stock = models.IntegerField(default=0, null=True, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)

    # Status fields
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="draft", null=True, blank=True
    )
    priority = models.CharField(
        max_length=20, choices=PRIORITY_CHOICES, default="medium", null=True, blank=True
    )
    is_featured = models.BooleanField(default=False, null=True, blank=True)
    is_available = models.BooleanField(default=True, null=True, blank=True)

    # Date fields
    release_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Metadata
    tags = models.CharField(
        max_length=200, null=True, blank=True, help_text="Comma-separated tags"
    )
    sku = models.CharField(max_length=50, unique=True, null=True, blank=True)

    search_fields = [
        index.SearchField("name"),
        index.SearchField("description"),
        index.AutocompleteField("name"),
        index.FilterField("id"),
    ]

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        """Show the product name."""
        return self.name

    def get_absolute_url(self):
        """Link to the product's edit page."""
        return reverse("product-update", kwargs={"pk": self.pk})

    @property
    def tag_list(self):
        """Split the comma-separated tags field into a list."""
        if self.tags:
            return [tag.strip() for tag in self.tags.split(",") if tag.strip()]

    @property
    def stock_status(self):
        """Bucket the stock count into out/low/in-stock."""
        if self.stock == 0:
            return "out_of_stock"
        elif self.stock < 10:
            return "low_stock"
        return "in_stock"


class Article(index.Indexed, models.Model):
    """A second indexed record, for the detail and search tests."""

    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("review", "Under Review"),
        ("published", "Published"),
    ]

    title = models.CharField(max_length=300)
    slug = models.SlugField(unique=True)
    author = models.CharField(max_length=100)
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, related_name="articles"
    )
    excerpt = models.TextField(max_length=500)
    content = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")
    views = models.IntegerField(default=0)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    tags = models.CharField(max_length=200, blank=True)

    search_fields = [
        index.SearchField("title"),
        index.SearchField("excerpt"),
        index.SearchField("content"),
        index.AutocompleteField("title"),
        index.FilterField("id"),
    ]

    class Meta:
        ordering = ["-published_at", "-created_at"]

    def __str__(self):
        """Show the article title."""
        return self.title

    def get_absolute_url(self):
        """Link to the article's detail page."""
        return reverse("article_detail", kwargs={"slug": self.slug})


class OrderLine(models.Model):
    """An order line, whose ``on_delete=PROTECT`` blocks deleting its product."""

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="order_lines",
        verbose_name="product",
        help_text="The product this order line is for.",
    )
    quantity = models.PositiveIntegerField(
        default=1,
        verbose_name="quantity",
        help_text="How many units of the product were ordered.",
    )

    class Meta:
        verbose_name = "order line"
        verbose_name_plural = "order lines"

    def __str__(self):
        """Show the order line's product and quantity."""
        return f"Order line for {self.product.name} (qty {self.quantity})"


class ShipmentLine(models.Model):
    """A shipment line, whose ``on_delete=RESTRICT`` blocks deleting its product."""

    product = models.ForeignKey(
        Product,
        on_delete=models.RESTRICT,
        related_name="shipment_lines",
        verbose_name="product",
        help_text="The product this shipment line is for.",
    )
    quantity = models.PositiveIntegerField(
        default=1,
        verbose_name="quantity",
        help_text="How many units of the product were shipped.",
    )

    class Meta:
        verbose_name = "shipment line"
        verbose_name_plural = "shipment lines"

    def __str__(self):
        """Show the shipment line's product and quantity."""
        return f"Shipment line for {self.product.name} (qty {self.quantity})"


class Project(models.Model):
    """A parent record with two related models, for the inline formset tests.

    One of them, ``ProjectNote``, reaches it by two relations.
    """

    name = models.CharField(
        max_length=200,
        verbose_name="name",
        help_text="The project's name.",
    )

    class Meta:
        verbose_name = "project"
        verbose_name_plural = "projects"

    def __str__(self):
        """Show the project name."""
        return self.name


class ProjectTask(models.Model):
    """A task belonging to a project, kept in order by its position."""

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="tasks",
        verbose_name="project",
        help_text="The project this task belongs to.",
    )
    title = models.CharField(
        max_length=200,
        verbose_name="title",
        help_text="The task's title.",
    )
    position = models.PositiveIntegerField(
        default=0,
        verbose_name="position",
        help_text="Where the task sits among its project's tasks, counting from zero.",
    )

    class Meta:
        ordering = ["position", "pk"]
        verbose_name = "project task"
        verbose_name_plural = "project tasks"

    def __str__(self):
        """Show the task title."""
        return self.title


class ProjectNote(models.Model):
    """A note reachable from ``Project`` by two relations.

    An inline formset over it must name ``fk_name`` and its ``fields``.
    """

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="notes",
        verbose_name="project",
        help_text="The project this note was written for.",
    )
    related_project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="cross_notes",
        verbose_name="related project",
        help_text="A second project this note cross-references, if any.",
    )
    text = models.CharField(
        max_length=200,
        verbose_name="text",
        help_text="The note's text.",
    )

    class Meta:
        verbose_name = "project note"
        verbose_name_plural = "project notes"

    def __str__(self):
        """Show the note text."""
        return self.text


class ExampleSiteSettings(SiteSettings):
    """A project's site settings, as a project subclasses the base."""

    tagline = models.CharField(
        max_length=100,
        default="Research data, kept well",
        blank=True,
        verbose_name="tagline",
        help_text="A short line shown under the site's name.",
    )

    class Meta:
        verbose_name = "site settings"
        verbose_name_plural = "site settings"
