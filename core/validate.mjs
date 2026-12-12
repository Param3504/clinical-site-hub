import AjvModule from "ajv";
import addFormatsModule from "ajv-formats";

const Ajv = AjvModule.default || AjvModule;
const addFormats = addFormatsModule.default || addFormatsModule;

export function createValidator(schema) {
  const ajv = new Ajv({ allErrors: true, strict: false });
  addFormats(ajv);
  const validate = ajv.compile(schema);
  return function validateClinic(clinic) {
    const valid = validate(clinic);
    const errors = valid
      ? []
      : (validate.errors || []).map((e) => ({
          path: e.instancePath || "/",
          message: e.message || "is invalid",
          keyword: e.keyword
        }));
    return { valid: !!valid, errors };
  };
}
