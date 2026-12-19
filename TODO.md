# TODO: Replace Google Sheet URL with Excel Upload System

## Information Gathered
- Exam model has both `sheet_url` and `sheet_file` fields; `sheet_file` is for uploads.
- Views like `schedule_exam` and `edit_exam` already handle file uploads.
- `schedule_exam_preview` still references `sheet_url` and needs updating.
- Templates have been updated to use file inputs.
- `SheetManagerModule.py` has `get_questions_from_excel` function.

## Plan
1. Remove `sheet_url` field from Exam model.
2. Update `schedule_exam_preview` view to handle file upload instead of sheet_url.
3. Ensure all views use `sheet_file` and `get_questions_from_excel`.
4. Update any remaining references in templates or code.
5. Create and run migration for model change.
6. Test the exam scheduling flow.

## Dependent Files
- proctor/core/models.py
- proctor/core/views.py
- proctor/core/templates/faculty_schedule_preview.html (if needed)
- proctor/core/Modules/SheetManagerModule.py (already has excel function)

## Followup Steps
- Run migrations after model change.
- Test scheduling an exam with Excel upload.
- Verify preview works with file upload.
