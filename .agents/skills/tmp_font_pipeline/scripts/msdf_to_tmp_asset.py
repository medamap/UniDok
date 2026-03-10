#!/usr/bin/env python3
"""
msdf-atlas-gen JSON + TTF cmap → TMP_FontAsset YAML .asset ブリッジスクリプト

必要なもの:
  pip install fonttools
  msdf-atlas-gen でアトラス生成済みの PNG + JSON

使い方:
  python3 msdf_to_tmp_asset.py \
    --ttf BIZUDPGothic-Regular.ttf \
    --atlas-json BIZUDPGothic-Regular_atlas.json \
    --atlas-png BIZUDPGothic-Regular_atlas.png \
    --output "BIZUDPGothic-Regular SDF.asset" \
    --font-guid 52b9c8bd6d1ce454fa816fd27e109e4b
"""
import json
import sys
import os
import argparse
import uuid
from fontTools.ttLib import TTFont


def load_cmap(ttf_path):
    """TTF の cmap テーブルから unicode → glyph index マッピングを取得"""
    font = TTFont(ttf_path)
    cmap_table = font.getBestCmap()
    font.close()
    return cmap_table  # {unicode_int: glyph_name}


def get_glyph_order(ttf_path):
    """glyph 名 → glyph index マッピングを取得"""
    font = TTFont(ttf_path)
    order = {name: i for i, name in enumerate(font.getGlyphOrder())}
    font.close()
    return order


def build_glyph_lookup(atlas_json_path):
    """msdf-atlas-gen JSON から glyph unicode または index → glyph data マッピングを構築"""
    with open(atlas_json_path) as f:
        data = json.load(f)
    glyphs = {}
    for g in data['glyphs']:
        k = g.get('unicode', g.get('index'))
        glyphs[k] = g
    return data, glyphs


def em_to_px(value, point_size, em_size=1.0):
    """em 単位 → ピクセル変換（msdf-atlas-gen の emSize=1）"""
    return value * point_size / em_size


def make_glyph_table_entry(glyph, idx, atlas_height, point_size):
    """TMP の m_GlyphTable エントリを生成"""
    pb = glyph.get('planeBounds', {})
    ab = glyph.get('atlasBounds', {})
    advance = em_to_px(glyph.get('advance', 0), point_size)

    if pb and ab:
        w = em_to_px(pb.get('right', 0) - pb.get('left', 0), point_size)
        h = em_to_px(pb.get('top', 0) - pb.get('bottom', 0), point_size)
        bx = em_to_px(pb.get('left', 0), point_size)
        by = em_to_px(pb.get('top', 0), point_size)
        ax = int(ab.get('left', 0))
        ay = int(ab.get('bottom', 0))  # TMP は bottom-left origin
        aw = int(ab.get('right', 0) - ab.get('left', 0))
        ah = int(ab.get('top', 0) - ab.get('bottom', 0))
    else:
        w = h = bx = by = 0.0
        ax = ay = aw = ah = 0

    return {
        'm_Index': glyph['index'],
        'm_Metrics': {
            'm_Width': round(w, 4),
            'm_Height': round(h, 4),
            'm_HorizontalBearingX': round(bx, 4),
            'm_HorizontalBearingY': round(by, 4),
            'm_HorizontalAdvance': round(advance, 4),
        },
        'm_GlyphRect': {'m_X': ax, 'm_Y': ay, 'm_Width': aw, 'm_Height': ah},
        'm_Scale': 1,
        'm_AtlasIndex': 0,
    }


def make_character_table_entry(unicode_val, glyph_index):
    return {
        'm_ElementType': 0,
        'm_Unicode': unicode_val,
        'm_GlyphIndex': glyph_index,
        'm_Scale': 1,
    }


def yaml_value(v, indent=0):
    """簡易 YAML シリアライザ"""
    pad = '  ' * indent
    if isinstance(v, dict):
        lines = ['{']
        for k, val in v.items():
            lines.append(f"{pad}  {k}: {yaml_value(val, indent+1)}")
        lines.append(pad + '}')
        return '\n'.join(lines)
    elif isinstance(v, float):
        return f'{v:.6g}'
    else:
        return str(v)


def write_tmp_asset(output_path, args, atlas_data, glyph_table, character_table,
                    tex_file_id, font_face_info, font_guid):
    metrics = atlas_data['metrics']
    atlas = atlas_data['atlas']
    point_size = atlas['size']
    atlas_w = atlas['width']
    atlas_h = atlas['height']

    # Ascender / Descender をピクセルに変換
    ascender = em_to_px(metrics['ascender'], point_size)
    descender = em_to_px(metrics['descender'], point_size)
    line_height = em_to_px(metrics['lineHeight'], point_size)
    underline_y = em_to_px(metrics.get('underlineY', -0.1), point_size)
    underline_t = em_to_px(metrics.get('underlineThickness', 0.05), point_size)

    glyph_yaml = []
    for entry in glyph_table:
        m = entry['m_Metrics']
        r = entry['m_GlyphRect']
        glyph_yaml.append(f"""  - m_Index: {entry['m_Index']}
    m_Metrics:
      m_Width: {m['m_Width']}
      m_Height: {m['m_Height']}
      m_HorizontalBearingX: {m['m_HorizontalBearingX']}
      m_HorizontalBearingY: {m['m_HorizontalBearingY']}
      m_HorizontalAdvance: {m['m_HorizontalAdvance']}
    m_GlyphRect:
      m_X: {r['m_X']}
      m_Y: {r['m_Y']}
      m_Width: {r['m_Width']}
      m_Height: {r['m_Height']}
    m_Scale: 1
    m_AtlasIndex: 0""")

    char_yaml = []
    for entry in character_table:
        char_yaml.append(f"""  - m_ElementType: 0
    m_Unicode: {entry['m_Unicode']}
    m_GlyphIndex: {entry['m_GlyphIndex']}
    m_Scale: 1""")

    font_name = font_face_info.get('family', 'Unknown')
    style_name = font_face_info.get('style', 'Regular')
    units_per_em = font_face_info.get('unitsPerEm', 2048)
    cap_height = em_to_px(font_face_info.get('capHeight', 0.75), point_size)
    x_height = em_to_px(font_face_info.get('xHeight', 0.5), point_size)

    asset_name = os.path.splitext(os.path.basename(output_path))[0]
    tex_name = asset_name.replace(' SDF', ' - Atlas')

    content = f"""%YAML 1.1
%TAG !u! tag:unity3d.com,2011:
--- !u!28 &{tex_file_id}
Texture2D:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_Name: {tex_name}
  m_ImageContentsHash:
    serializedVersion: 2
    Hash: 00000000000000000000000000000000
  m_IsAlphaChannelOptional: 0
  serializedVersion: 4
  m_Width: {atlas_w}
  m_Height: {atlas_h}
  m_CompleteImageSize: {atlas_w * atlas_h}
  m_MipsStripped: 0
  m_TextureFormat: 1
  m_MipCount: 1
  m_IsReadable: 1
  m_IsPreProcessed: 0
  m_IgnoreMipmapLimit: 1
  m_MipmapLimitGroupName: 
  m_StreamingMipmaps: 0
  m_StreamingMipmapsPriority: 0
  m_VTOnly: 0
  m_AlphaIsTransparency: 0
  m_ImageCount: 1
  m_TextureDimension: 2
  m_TextureSettings:
    serializedVersion: 2
    m_FilterMode: 1
    m_Aniso: 1
    m_MipBias: 0
    m_WrapU: 0
    m_WrapV: 0
    m_WrapW: 0
  m_LightmapFormat: 0
  m_ColorSpace: 1
  m_PlatformBlob: 
  image data: 0
  _typelessdata: 
  m_StreamData:
    serializedVersion: 2
    offset: 0
    size: 0
    path: 
--- !u!114 &11400000
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: 0}}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {{fileID: 11500000, guid: 71c1514a6bd24e1e882cebbe1904ce04, type: 3}}
  m_Name: {asset_name}
  m_EditorClassIdentifier: Unity.TextMeshPro::TMPro.TMP_FontAsset
  m_Version: 1.1.0
  m_FaceInfo:
    m_FaceIndex: 0
    m_FamilyName: {font_name}
    m_StyleName: {style_name}
    m_PointSize: {point_size}
    m_Scale: 1
    m_UnitsPerEM: {units_per_em}
    m_LineHeight: {round(line_height, 4)}
    m_AscentLine: {round(ascender, 4)}
    m_CapLine: {round(cap_height, 4)}
    m_MeanLine: {round(x_height, 4)}
    m_Baseline: 0
    m_DescentLine: {round(descender, 4)}
    m_SuperscriptOffset: {round(ascender, 4)}
    m_SuperscriptSize: 0.5
    m_SubscriptOffset: {round(descender, 4)}
    m_SubscriptSize: 0.5
    m_UnderlineOffset: {round(underline_y, 4)}
    m_UnderlineThickness: {round(underline_t, 4)}
    m_StrikethroughOffset: {round(x_height * 0.4, 4)}
    m_StrikethroughThickness: {round(underline_t, 4)}
    m_TabWidth: {round(point_size * 0.333, 4)}
  m_Material: {{fileID: 0}}
  m_SourceFontFileGUID: {font_guid}
  m_CreationSettings:
    sourceFontFileName: 
    sourceFontFileGUID: 
    faceIndex: 0
    pointSizeSamplingMode: 0
    pointSize: 0
    padding: 0
    paddingMode: 0
    packingMode: 0
    atlasWidth: 0
    atlasHeight: 0
    characterSetSelectionMode: 0
    characterSequence: 
    referencedFontAssetGUID: 
    referencedTextAssetGUID: 
    fontStyle: 0
    fontStyleModifier: 0
    renderMode: 0
    includeFontFeatures: 0
  m_SourceFontFile: {{fileID: 12800000, guid: {font_guid}, type: 3}}
  m_SourceFontFilePath: 
  m_AtlasPopulationMode: 0
  InternalDynamicOS: 0
  m_GlyphTable:
{chr(10).join(glyph_yaml)}
  m_CharacterTable:
{chr(10).join(char_yaml)}
  m_AtlasTextures:
  - {{fileID: {tex_file_id}}}
  m_AtlasTextureIndex: 0
  m_IsMultiAtlasTexturesEnabled: 0
  m_GetFontFeatures: 1
  m_ClearDynamicDataOnBuild: 0
  m_AtlasWidth: {atlas_w}
  m_AtlasHeight: {atlas_h}
  m_AtlasPadding: 2
  m_AtlasRenderMode: 4156
  m_UsedGlyphRects: []
  m_FreeGlyphRects: []
  m_FontFeatureTable:
    m_MultipleSubstitutionRecords: []
    m_LigatureSubstitutionRecords: []
    m_GlyphPairAdjustmentRecords: []
    m_MarkToBaseAdjustmentRecords: []
    m_MarkToMarkAdjustmentRecords: []
  m_ShouldReimportFontFeatures: 0
  m_FallbackFontAssetTable: []
  m_FontWeightTable:
  - regularTypeface: {{fileID: 0}}
    italicTypeface: {{fileID: 0}}
  - regularTypeface: {{fileID: 0}}
    italicTypeface: {{fileID: 0}}
  - regularTypeface: {{fileID: 0}}
    italicTypeface: {{fileID: 0}}
  - regularTypeface: {{fileID: 0}}
    italicTypeface: {{fileID: 0}}
  - regularTypeface: {{fileID: 0}}
    italicTypeface: {{fileID: 0}}
  - regularTypeface: {{fileID: 0}}
    italicTypeface: {{fileID: 0}}
  - regularTypeface: {{fileID: 0}}
    italicTypeface: {{fileID: 0}}
  - regularTypeface: {{fileID: 0}}
    italicTypeface: {{fileID: 0}}
  - regularTypeface: {{fileID: 0}}
    italicTypeface: {{fileID: 0}}
  - regularTypeface: {{fileID: 0}}
    italicTypeface: {{fileID: 0}}
  fontWeights: []
  normalStyle: 0
  normalSpacingOffset: 0
  boldStyle: 0.75
  boldSpacing: 7
  italicStyle: 35
  tabSize: 10
  m_fontInfo:
    Name: 
    PointSize: 0
    Scale: 0
    CharacterCount: 0
    LineHeight: 0
    Baseline: 0
    Ascender: 0
    CapHeight: 0
    Descender: 0
    CenterLine: 0
    SuperscriptOffset: 0
    SubscriptOffset: 0
    SubSize: 0
    Underline: 0
    UnderlineThickness: 0
    strikethrough: 0
    strikethroughThickness: 0
    TabWidth: 0
    Padding: 0
    AtlasWidth: 0
    AtlasHeight: 0
  m_glyphInfoList: []
  m_KerningTable:
    kerningPairs: []
  fallbackFontAssets: []
  atlas: {{fileID: 0}}
"""
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Written: {output_path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--ttf', required=False, help='Path to the source TTF/OTF font file (required for generation)')
    parser.add_argument('--atlas-json', required=False, help='Path to the msdf-atlas-gen JSON layout output')
    parser.add_argument('--atlas-png', required=False, help='Path to the msdf-atlas-gen PNG atlas output')
    parser.add_argument('--output', required=False, help='Path where the .asset file should be saved')
    parser.add_argument('--font-guid', default='', help='Optional GUID to embed in the asset for the source Font object')
    parser.add_argument('--point-size', type=int, default=32)
    parser.add_argument('--download-fallback-chars', metavar='OUT_FILE', help='Download the standard Japanese character set (by kgsi) to the specified path and exit.')
    args = parser.parse_args()

    if args.download_fallback_chars:
        print(f"Downloading standard Japanese character set (Credit: kgsi)...")
        gist_url = "https://gist.githubusercontent.com/kgsi/ed2f1c5696a2211c1fd1e1e198c96ee4/raw/"
        try:
            import urllib.request
            urllib.request.urlretrieve(gist_url, args.download_fallback_chars)
            print(f"Successfully downloaded to: {args.download_fallback_chars}")
            print("You can now use this file with the -charset flag in msdf-atlas-gen.")
        except Exception as e:
            print(f"Failed to download: {e}")
            sys.exit(1)
        sys.exit(0)

    if not all([args.ttf, args.atlas_json, args.atlas_png, args.output]):
        parser.error("The following arguments are required when not downloading: --ttf, --atlas-json, --atlas-png, --output")

    print(f"Loading TTF cmap from: {args.ttf}")
    cmap = load_cmap(args.ttf)
    glyph_order = get_glyph_order(args.ttf)
    print(f"  cmap entries: {len(cmap)}")

    # glyph name → index の逆引き
    name_to_index = glyph_order

    print(f"Loading atlas JSON from: {args.atlas_json}")
    atlas_data, glyph_by_index = build_glyph_lookup(args.atlas_json)
    atlas = atlas_data['atlas']
    point_size = atlas.get('size', args.point_size)
    atlas_h = atlas.get('height', 4096)

    # glyph table 構築（atlas に存在するもののみ）
    glyph_table = []
    
    # 逆引き用に unicode から TTF glyph index を取得するヘルパー
    def get_ttf_glyph_index(unicode_val_or_idx):
        if unicode_val_or_idx in cmap:
            name = cmap[unicode_val_or_idx]
            return name_to_index.get(name, unicode_val_or_idx)
        return unicode_val_or_idx

    for key, g in glyph_by_index.items():
        if 'planeBounds' in g:  # 空グリフを除外
            real_index = get_ttf_glyph_index(key)
            # Create a clone to safely modify 'index' for TMP schema
            g_clone = dict(g)
            g_clone['index'] = real_index
            glyph_table.append(make_glyph_table_entry(g_clone, real_index, atlas_h, point_size))

    print(f"  glyph table entries: {len(glyph_table)}")

    # character table 構築: unicode → glyph_name → glyph_index
    character_table = []
    valid_glyph_indices = {g['m_Index'] for g in glyph_table}
    for unicode_val, glyph_name in cmap.items():
        glyph_idx = name_to_index.get(glyph_name)
        if glyph_idx is not None and glyph_idx in valid_glyph_indices:
            character_table.append(make_character_table_entry(unicode_val, glyph_idx))

    print(f"  character table entries: {len(character_table)}")

    # フォントメタ情報を TTF から取得
    font = TTFont(args.ttf)
    name_table = font['name']
    os2 = font['OS/2']
    head = font['head']
    font_face_info = {
        'family': name_table.getBestFamilyName() or 'Unknown',
        'style': name_table.getBestSubFamilyName() or 'Regular',
        'unitsPerEm': head.unitsPerEm,
        'capHeight': os2.sCapHeight / head.unitsPerEm if hasattr(os2, 'sCapHeight') and os2.sCapHeight else 0.75,
        'xHeight': os2.sxHeight / head.unitsPerEm if hasattr(os2, 'sxHeight') and os2.sxHeight else 0.5,
    }
    font.close()
    print(f"  font: {font_face_info['family']} {font_face_info['style']}")

    # ランダムな負の fileID を生成（TMP 形式）
    tex_file_id = -abs(int(uuid.uuid4().int) % (2**60))

    print(f"Writing TMP asset: {args.output}")
    write_tmp_asset(args.output, args, atlas_data, glyph_table, character_table,
                    tex_file_id, font_face_info, args.font_guid)

    print("Done!")
    print(f"IMPORTANT: Also copy the atlas PNG to the same folder as:")
    print(f"  {os.path.splitext(args.output)[0]} Atlas.png")
    print(f"Then import both files into Unity (the .asset file will reference the PNG texture separately)")


if __name__ == '__main__':
    main()
