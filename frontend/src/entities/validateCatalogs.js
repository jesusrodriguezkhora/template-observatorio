export function validateCatalogs(catalogs, entitiesByKey) {
  const errors = [];
  const seen = new Set();

  for (const catalog of catalogs) {
    const where = `Catálogo "${catalog.key}"`;

    if (!catalog.key) {
      errors.push("Hay un catálogo sin key");
      continue;
    }
    if (seen.has(catalog.key)) {
      errors.push(`${where}: la clave está repetida`);
    }
    seen.add(catalog.key);

    if (entitiesByKey.has(catalog.key)) {
      errors.push(`${where}: ya existe una entidad con esa clave`);
    }
    if (!catalog.displayField) {
      errors.push(`${where}: falta displayField`);
    }
    if (catalog.linkField !== undefined && typeof catalog.linkField !== "string") {
      errors.push(`${where}: "linkField" debe ser el nombre de un campo`);
    }
    if (catalog.image !== undefined && typeof catalog.image !== "string") {
      errors.push(`${where}: "image" debe ser una ruta con {id}, por ejemplo "/aue/{id}.svg"`);
    }
    if (catalog.colors !== undefined) {
      const { background, text } = catalog.colors ?? {};
      if (typeof background !== "string" || typeof text !== "string") {
        errors.push(`${where}: "colors" debe ser { background: "campo", text: "campo" }`);
      }
    }
    if (catalog.colorsFrom !== undefined) {
      const { catalog: parentKey, field } = catalog.colorsFrom ?? {};
      const parent = catalogs.find((other) => other.key === parentKey);
      if (typeof field !== "string") {
        errors.push(`${where}: "colorsFrom" necesita "field" (el campo con el id del otro catálogo)`);
      }
      if (!parent?.colors) {
        errors.push(`${where}: "colorsFrom.catalog" debe ser un catálogo con "colors"`);
      }
      if (catalog.colors !== undefined) {
        errors.push(`${where}: usa "colors" o "colorsFrom", no los dos`);
      }
    }
  }

  return errors;
}