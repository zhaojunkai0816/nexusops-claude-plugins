# Skill Review Cases

## 1. Skills reference each other in a cycle
**Problem:** Each Skill expects the other to load it, so no clear owner or entry path exists.

**Better:** Choose a primary entry and explicit one-way dependencies, or combine the methods when they form one inseparable task.

## 2. General methodology copied into stack-specific plugins
**Problem:** The same method is independently maintained across several technology plugins and drifts.

**Better:** Keep generic method in one shared Skill; stack-specific Skills own only actual technology differences. Avoid a shared dependency if the host cannot load it reliably.

## 3. Split by line count
**Problem:** A Skill is broken into many small files solely to reduce the main file length.

**Better:** Split by task-specific loading need and maintenance ownership, not line count.

## 4. Description written as a workflow
**Problem:** Description contains the full step-by-step procedure.

**Better:** Description identifies the task; body owns the method.

## 5. Agent and Skill both own methodology
**Problem:** Agent body duplicates the method of a preloaded Skill.

**Better:** Agent owns role and execution contract; Skill owns methodology; assemble through supported Agent preload.

## 6. Script replaces semantic judgment
**Problem:** A similarity score or regex automatically declares two Skills duplicates and deletes one.

**Better:** Script locates candidates; the model judges responsibility, consumers, and meaning. Deletion requires evidence.

## 7. Body improved but wiring ignored
**Problem:** A new Skill exists but no Agent preloads it, no entry exposes it, or its description cannot be selected.

**Better:** Review consumers and assembly. Distinguish explicit invocation, Agent preload, host registration, and actual runtime behavior.
