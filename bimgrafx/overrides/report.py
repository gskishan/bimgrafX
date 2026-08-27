from frappe.utils.xlsxutils import XLSXMetadata, XLSXStyleBuilder


class ReportXLSXMixin:
	"""
	Custom XLSX styling for ERPNext reports.

	Currently applies custom styling to:
	- Profit and Loss Statement
	"""

	def get_xlsx_styles_from_module(
		self, metadata: XLSXMetadata
	) -> dict | None:

		# Only customize Profit and Loss Statement
		if self.name != "Profit and Loss Statement":
			return super().get_xlsx_styles_from_module(metadata)

		return get_profit_and_loss_xlsx_styles(metadata)


def get_profit_and_loss_xlsx_styles(
	metadata: XLSXMetadata,
) -> dict:

	"""
	Customize the Profit and Loss Statement Excel export.

	Bold:
	- Parent / Group account rows
	- Total Income
	- Total Expense
	- Profit for the year

	The complete row is bold, so the Account column
	and all Amount columns become bold together.
	"""

	# ---------------------------------------------------------
	# Start with normal Frappe XLSX styling
	# ---------------------------------------------------------

	builder = XLSXStyleBuilder(
		metadata,
		default_styling=True,
	)

	# ---------------------------------------------------------
	# Bold style
	# ---------------------------------------------------------

	bold_style = builder.register_style({
		"bold": True
	})

	# ---------------------------------------------------------
	# Process P&L rows
	# ---------------------------------------------------------

	for row_idx, row in metadata.row_map.items():

		if not isinstance(row, dict):
			continue

		# -----------------------------------------------------
		# Account name
		# -----------------------------------------------------

		account = row.get("account") or ""
		account = str(account).strip()

		# ERPNext puts quotes around Total/Profit labels
		clean_account = account.strip("'\"").strip()

		# -----------------------------------------------------
		# Parent / Group Account
		# -----------------------------------------------------

		is_group = bool(row.get("is_group"))

		# -----------------------------------------------------
		# Total Income / Total Expense
		# -----------------------------------------------------

		is_total = clean_account.lower().startswith("total ")

		# -----------------------------------------------------
		# Profit for the year
		# -----------------------------------------------------

		is_profit = clean_account.lower() in {
			"profit for the year",
			"profit for the period",
			"net profit",
			"net profit/loss",
		}

		# -----------------------------------------------------
		# Apply bold to complete row
		# -----------------------------------------------------

		if is_group or is_total or is_profit:

			builder.style_row(
				row_idx,
				bold_style,
			)

	return builder.result
