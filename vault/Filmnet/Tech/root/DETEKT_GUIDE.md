---
tags:
  - filmnet
  - tech
aliases:
  - "DETEKT GUIDE"
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: root
source_repo: filmnet-kmp
source_path: docs/standards/DETEKT_GUIDE.md
source_sha: 1f143b78e1c8b321a41ef9f09f3f3fc06ad82ea6e04a41f5cec64c064a1f5aea
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Detekt - Static Code Analysis Guide

This guide explains how to use Detekt for automated code quality checks in the Filmnet project.

## What is Detekt?

Detekt is a static code analysis tool for Kotlin that helps maintain code quality by detecting:
- Code smells
- Complex code
- Potential bugs
- Style violations
- Best practice violations

## Running Detekt

### Command Line

```bash
# Run detekt on all modules
./gradlew detektAll

# Run detekt with automatic fixes (where possible)
./gradlew detekt --auto-correct

# Generate a baseline to ignore existing issues
./gradlew detektBaseline
```

### Git hooks

**One-time setup per clone** (required so Git uses the tracked hooks directory):

```bash
git config core.hooksPath .githooks
```

#### Pre-commit

This repo ships [`.githooks/pre-commit`](../.githooks/pre-commit), which runs `./gradlew preCommitVerification` so commits are blocked when **Detekt** fails or any **`testDebugUnitTest`** task fails. That Gradle task depends on root **`detektAll`**, every subproject’s **`testDebugUnitTest`** when that task exists (Kotlin Multiplatform **`commonTest`** on the Android JVM unit-test runner), and **`mobileUnitTestsDebug`** on **`:apps:androidMobileApp`** (flavored app: **`testProductionDebugUnitTest`** + **`testStagingDebugUnitTest`**).

To bypass the hook for a single commit (use sparingly): `git commit --no-verify`.

#### Pre-push (protected branches)

[`.githooks/pre-push`](../.githooks/pre-push) blocks direct pushes to **`main`** and **`develop`**. Push a feature branch and open a pull request instead.

To bypass for a single push (use sparingly): `git push --no-verify`.

#### Semantic pre-push review (optional)

Claude Code CLI can review your diff before push (architecture, MVVM, localization). Default is **manual**; opt in to run on every push via git config. Full workflow: **[PRE_PUSH_REVIEW.md](./development/PRE_PUSH_REVIEW.md)**.

```bash
./scripts/claude-pre-push-review.sh
git config filmnet.claudePrePushReview true   # optional: hook runs review on push
```

Local hooks can be skipped with `--no-verify` or omitted if `core.hooksPath` was never set. For team-wide enforcement, enable **GitHub branch protection** on `main` and `develop` — full checklist: **[GITHUB_BRANCH_PROTECTION.md](./development/GITHUB_BRANCH_PROTECTION.md)**.

### Detekt baseline budget

`preCommitVerification` also runs **`scripts/verify-detekt-baseline-budget.sh`**, which counts `<ID>` entries across `apps/androidMobileApp/detekt-baseline*.xml` and fails if the total exceeds **`apps/androidMobileApp/detekt-baseline-budget.txt`**.

- **Policy:** fix violations or remove baseline entries — do not raise the budget without review.
- **Burn-down:** when the baseline shrinks, lower the budget file to lock in progress.

### Who may merge / push to main?

Git cannot enforce “only one person” by itself. On **GitHub**:

- **[`CODEOWNERS`](../.github/CODEOWNERS)** — `@benjimkh` owns all paths; every PR needs your review when branch protection requires Code Owner approval.
- **Ruleset** — PR required for `main` / `develop`; after you approve, collaborators with **Write** may merge. You retain bypass for optional direct push.

See **[GITHUB_BRANCH_PROTECTION.md](./development/GITHUB_BRANCH_PROTECTION.md)** for import steps and the ruleset JSON.

Gradle **`detekt { }`** blocks live in `build.gradle.kts` files; GitHub cannot assign owners to part of a file. Watch PRs that edit root or app module Gradle for Detekt removals — CI runs `./gradlew preCommitVerification` on every PR (includes `detektAll`).

### IDE Integration

1. **Install Detekt Plugin:**
   - Open Android Studio/IntelliJ IDEA
   - Go to `Settings > Plugins`
   - Search for "Detekt"
   - Install and restart IDE

2. **Configure Plugin:**
   - Go to `Settings > Tools > Detekt`
   - Set configuration file to: `<project-root>/detekt.yml`
   - Enable "Run detekt on the fly"

3. **View Issues:**
   - Issues will be highlighted in the editor
   - Check the "Detekt" tool window for a summary

## Design system rules

`:apps:androidMobileApp` merges **`detekt-design-system.yml`** with the root config:

- **`ForbiddenImport`:** `ir.filmnet.icons.R` — use `filmnetImagePainter` / `filmnetIconPainter` in `ui/designsystem/`.
- **`ForbiddenComment`:** flags common violations (`Color(0x…)`, raw `padding(8.dp)` / `padding(16.dp)`).

Also run **`./gradlew verifyDesignSystem`** (shell checks for iOS `Theme.swift` / `Typography.swift` and Android icon imports). See [DESIGN_SYSTEM_ENFORCEMENT.md](DESIGN_SYSTEM_ENFORCEMENT.md).

### Mobile UI file naming

Patterns live in **`detekt-mobile-naming.yml`**; enforcement is **`./gradlew verifyMobileFileNames`** (also runs on pre-commit). See [MOBILE_FILE_NAMING.md](MOBILE_FILE_NAMING.md).

---

## Rules Enforced

### Null Safety
- **UnsafeCast**: Never use `as` for casting, use `as?` instead
- **UnsafeCallOnNullableType**: Avoid using `!!`
- **UnnecessaryNotNullOperator**: Remove unnecessary `!!`

### Code Complexity
- **NestedBlockDepth**: Maximum 4 levels of nesting
- **ComplexMethod**: Maximum cyclomatic complexity of 15
- **ComplexCondition**: Maximum 4 conditions combined
- **LongMethod**: Maximum 60 lines per method
- **LongParameterList**: Maximum 6 parameters (7 for constructors)

### Code Structure
- **TooManyFunctions**: Maximum 15 functions per class
- **ReturnCount**: Maximum 3 return statements
- **MaxLineLength**: Maximum 120 characters per line

## Suppressing Issues

Sometimes you need to suppress a specific issue. Use `@Suppress` annotation:

```kotlin
@Suppress("ComplexMethod")
fun complexLegacyMethod() {
    // Complex logic that can't be easily refactored
}

@Suppress("MagicNumber")
val TIMEOUT = 5000 // milliseconds
```

**Important:** Only suppress issues when absolutely necessary and document why.

## Baseline File

The baseline file (`detekt-baseline.xml`) contains issues from existing code that are ignored.
This allows you to:
- Start using Detekt without fixing all existing issues
- Focus on preventing new issues
- Gradually fix old issues

**Do not commit the baseline file to git** (it's in `.gitignore`).

## CI/CD Integration

CI runs the same bundle as the pre-commit hook:

```bash
./gradlew preCommitVerification
```

Workflow: [`.github/workflows/pre-commit-verification.yml`](../.github/workflows/pre-commit-verification.yml) (Detekt + design-system script + mobile file naming + unit tests). The build fails on Detekt issues not in a baseline, script violations, or failing tests.

## Common Issues and Solutions

### Issue: "Nested block depth exceeded"
**Solution:** Extract nested logic into separate functions or use functional approaches.

**Before:**
```kotlin
for (item in items) {
    if (item.isValid) {
        for (child in item.children) {
            if (child.isActive) {
                // Too nested!
            }
        }
    }
}
```

**After:**
```kotlin
items.filter { it.isValid }
    .flatMap { it.children }
    .filter { it.isActive }
    .forEach { processChild(it) }
```

### Issue: "Long parameter list"
**Solution:** Group related parameters into data classes.

**Before:**
```kotlin
fun createUser(name: String, email: String, age: Int,
               country: String, city: String, phone: String)
```

**After:**
```kotlin
data class UserInfo(val name: String, val email: String, val age: Int)
data class ContactInfo(val country: String, val city: String, val phone: String)

fun createUser(userInfo: UserInfo, contactInfo: ContactInfo)
```

### Issue: "Unsafe cast"
**Solution:** Use safe cast with null handling.

**Before:**
```kotlin
val user = obj as User
val name = user.name
```

**After:**
```kotlin
val user = obj as? User ?: return
val name = user.name

// Or
val name = (obj as? User)?.name
```

### Issue: "Complex method"
**Solution:** Break down into smaller functions.

**Before:**
```kotlin
fun processOrder(order: Order): Result {
    // 50 lines of complex logic
}
```

**After:**
```kotlin
fun processOrder(order: Order): Result {
    val validated = validateOrder(order) ?: return Result.Invalid
    val processed = processPayment(validated) ?: return Result.PaymentFailed
    return finalizeOrder(processed)
}

private fun validateOrder(order: Order): ValidatedOrder? { /* ... */ }
private fun processPayment(order: ValidatedOrder): ProcessedOrder? { /* ... */ }
private fun finalizeOrder(order: ProcessedOrder): Result { /* ... */ }
```

## Best Practices

1. **Run Detekt Before Committing:**
   ```bash
   ./gradlew detektAll
   ```

2. **Fix Issues Immediately:**
   - Don't let issues accumulate
   - Fix issues as you write code

3. **Review Detekt Reports:**
   - Check generated reports in `build/reports/detekt/`
   - Understand why rules are triggered

4. **Educate Team:**
   - Share this guide with team members
   - Discuss complex issues in code reviews

5. **Keep Configuration Updated:**
   - Review `detekt.yml` periodically
   - Adjust thresholds if needed

## Resources

- [Detekt Documentation](https://detekt.dev/)
- [Detekt Rules](https://detekt.dev/docs/rules/complexity)
- [Filmnet Coding Standards](./CODING_STANDARDS.md)
