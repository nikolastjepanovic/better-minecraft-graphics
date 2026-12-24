import java.nio.file.*; import java.util.*; import java.util.regex.*; import org.lwjgl.util.shaderc.Shaderc;
public class Check {
    static Path ours, game; static Pattern INC = Pattern.compile("^\\s*#include <(\\w+):(.+)>\\s*$");
    static Path find(String ns, String rel) { Path a = ours.resolve(ns).resolve("shaders").resolve(rel); return Files.exists(a) ? a : game.resolve(rel); }
    static void add(Path f, StringBuilder o, Set<Path> seen) throws Exception {
        for (String l : Files.readAllLines(f)) { Matcher m = INC.matcher(l); if (m.matches()) { Path p = find(m.group(1), "include/" + m.group(2)); if (seen.add(p)) add(p, o, seen); } else o.append(l).append('\n'); } }
    public static void main(String[] a) throws Exception {
        ours = Path.of(a[0]); game = Path.of(a[1]); long c = Shaderc.shaderc_compiler_initialize(); int bad = 0, n = 0;
        String T = "MULTIDRAW_TERRAIN PER_FACE_INCREMENT=2 PER_BAKED_FACE_INCREMENT=8 PER_BAKED_FACE_VERTEX_INCREMENT=2";
        String[][] all = {{"minecraft:core/terrain", T, T + " ALPHA_CUTOUT=0.5", T + " ALPHA_CUTOUT=0.01", T + " OIT_ALPHA_ONLY", "PER_FACE_INCREMENT=2 PER_BAKED_FACE_INCREMENT=8 PER_BAKED_FACE_VERTEX_INCREMENT=2"},
            {"bmg:core/shadow", T, T + " ALPHA_CUTOUT=0.5", T + " EYE", T + " EYE ALPHA_CUTOUT=0.85"}, {"bmg:core/shadow_thing", "ALPHA_CUTOUT=0.3"},
            {"minecraft:core/entity", "ALPHA_CUTOUT=0.1", "PER_FACE_LIGHTING ALPHA_CUTOUT=0.1", "NO_CARDINAL_LIGHTING NO_OVERLAY", "EMISSIVE NO_OVERLAY NO_CARDINAL_LIGHTING", "GLINT ALPHA_CUTOUT=0.1", "DISSOLVE", "OIT_ALPHA_ONLY NO_OVERLAY"},
            {"minecraft:core/item", "ALPHA_CUTOUT=0.1", "GLINT ALPHA_CUTOUT=0.1", "GLINT GLINT_SPECIAL ALPHA_CUTOUT=0.1", "OIT_ALPHA_ONLY"},
            {"minecraft:core/block", "", "ALPHA_CUTOUT=0.5", "OIT_ALPHA_ONLY"}, {"minecraft:core/particle", "", "WEATHER", "OIT_ALPHA_ONLY"},
            {"bmg:core/sky", ""}, {"bmg:core/clouds", ""}, {"bmg:core/end", ""}, {"bmg:core/rays", ""}, {"bmg:core/bounce", ""}, {"bmg:core/glow", "", "FIRST"}, {"bmg:core/finish", ""}, {"bmg:core/smooth", ""}};
        for (String[] s : all) for (int v = 1; v < s.length; v++) for (String end : new String[]{".vsh", ".fsh"}) {
            String[] id = s[0].split(":"); Path f = find(id[0], id[1] + end);
            if (!Files.exists(f)) f = find(id[0], end.equals(".vsh") ? "core/sky.vsh" : "core/shadow.fsh");
            StringBuilder o = new StringBuilder(); add(f, o, new HashSet<>());
            long opt = Shaderc.shaderc_compile_options_initialize(); Shaderc.shaderc_compile_options_set_auto_bind_uniforms(opt, true); Shaderc.shaderc_compile_options_set_auto_map_locations(opt, true);
            for (String d : s[v].split(" ")) if (!d.isEmpty()) { String[] q = d.split("="); Shaderc.shaderc_compile_options_add_macro_definition(opt, q[0], q.length > 1 ? q[1] : ""); }
            long r = Shaderc.shaderc_compile_into_spv(c, o.toString(), end.equals(".vsh") ? Shaderc.shaderc_vertex_shader : Shaderc.shaderc_fragment_shader, s[0] + end, "main", opt); n++;
            if (Shaderc.shaderc_result_get_compilation_status(r) != 0) { bad++; String[] lines = o.toString().split("\n"); System.out.println("== " + s[0] + end + " [" + s[v] + "]"); int k = 0;
                for (String e : Shaderc.shaderc_result_get_error_message(r).split("\n")) { if (k++ > 3) break; System.out.println(e); Matcher m = Pattern.compile(":(\\d+):").matcher(e); if (m.find()) System.out.println("   > " + lines[Integer.parseInt(m.group(1)) - 1].trim()); } }
        }
        System.out.println(n + " shaders, " + bad + " broken");
    }
}
