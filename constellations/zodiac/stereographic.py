from utils_stereographic import *
from utils_3d import *

SAVE_EACH_PIECE_PNG = False
GENERATTE_3D = True

def generate_3d(all_border_lines: ListOfSkylines, 
                all_constellation_lines: ListOfSkylines, 
                all_star_places: ListOfSkypoints, 
                ecliptic: ListOfSkypoints,
                equinox: ListOfSkypoints,
                proj_vals: ProjVals, 
                hmg,
                hmg2):

    scale_multilier = 103.27*69.5/71.6
    star_multiplier = 1.2

    clearance = 0.02
    base_thickness_mm = 2
    line_depth_mm = 0.1
    stripe_width = 0.005

    # def condition_border_lines(border_lines: ListOfSkylines, angle_res_deg: float=1):
    #     out_list = ListOfSkylines()
    #     out_list.list_of_skylines = []

    #     for line in border_lines.list_of_skylines:
    #         distance_ra = line.point_data_1.ra_dec_deg.right_ascension_deg


    # all_border_lines = condition_border_lines(border_lines = all_border_lines, angle_res_deg=1)

    # borders.print_points()
    list_of_separated_constellations = all_border_lines.get_a_list_of_separated_constellations()
    # print(list_of_separated_constellations)
    # import time
    # time.sleep(10000)
    # list_of_separated_constellations = ["UMI", "DRA", "CAS", "PER", "HER", "CRB", "UMA"]
    # list_of_separated_constellations = ["AND", "AQL", "ARI", "AUR", "BOO", "CAM", "CNC", "CVN", "CMA", "CMI", "CAP", "CAS", "CEP", "CET", "COM", "CRA", "CRB", "CRV", "CRT", "CYG", "DEL", "DRA", "EQU", "ERI", "FOR", "GEM", "HER", "HYA", "LAC", "LEO", "LMI", "LEP", "LIB", "LYN", "LYR", "MIC", "MON", "OPH", "ORI", "PEG", "PER", "PSC", "PSA", "PYX", "SGE", "SGR", "SCO", "SCL", "SCT", "SER", "SER", "SER", "SEX", "TAU", "TEL", "TRI", "UMA", "UMI", "VIR", "VUL"]
    list_of_separated_constellations = ["CAS", "AND", "CVN", "CMI", "DRA", "LMI", "CNC", "GEM", "ARI", "CAM", "BOO", "AUR", "PEG", "PER", "CEP", "COM", "LAC", "HER", "EQU", "TRI", "LYN", "UMI", "CYG", "LYR", "SGE", "VUL", "DEL", "UMA", "CRB"]
    # list_of_separated_constellations = ["DRA", "LMI"]
    # list_of_separated_constellations = ['CAS', 'AND', 'CVN', 'CMI', 'DRA', 'LMI', 'CNC', 'GEM', 'ARI', 'CAM', 'BOO', 'AUR', 'PEG', 'PER', 'CEP', 'COM', 'LAC', 'HER', 'EQU', 'TRI', 'LYN', 'UMI', 'CYG', 'LYR', 'SGE', 'VUL', 'DEL', 'UMA', 'CRB', 'SER1']
    # list_of_separated_constellations = ['LMI', 'CNC', 'GEM', 'ARI', 'CAM', 'BOO']

    # combined_star_body = generate_stars_str_grph_3d(stars, proj_vals, hmg, hmg2, clearance, base_thickness_mm, radius=0.004, multiplier=multiplier)



    list_of_puzzle_pieces: list[OnePieceOfPuzzle] = []

    for constellation in list_of_separated_constellations:
        # remover_list_of_drawing: list[ClosedDrawing] = []
        print(constellation)

        puzzle_piece = get_puzzle_piece(    constellation = constellation,
                                            all_constellation_lines = all_constellation_lines,
                                            all_star_places = all_star_places,
                                            all_border_lines = all_border_lines,
                                            proj_vals = proj_vals,
                                            line_depth_mm = line_depth_mm,
                                            base_thickness_mm = base_thickness_mm,
                                            hmg2 = hmg2,
                                            hmg = hmg,
                                            star_multiplier = star_multiplier,
                                            stripe_width = stripe_width,
                                            projection = ProjType.Stereographic,
        )

        list_of_puzzle_pieces.append(puzzle_piece)








        if SAVE_EACH_PIECE_PNG:
            puzzle_piece.plot_my_drawing(save=True, dest = f"pieces/{constellation}.png")
            # print(constellation)

    if GENERATTE_3D:

        # plot_a_list_of_closedDrawing(remover_list_of_drawing)


        # ECLIPTIC LINES 
        eclitic_dots, _ = get_projection_for_stars( ecliptic,
                                                    proj_vals = proj_vals, 
                                                    base_thickness_mm = base_thickness_mm,
                                                    hmg2 = hmg2, 
                                                    hmg = hmg,
                                                    star_multiplier = scale_multilier,
                                                    projection=ProjType.Stereographic
                                                    )

        ecliptic_remover__body = get_ecliptic_lines(eclitic_dots = eclitic_dots,
                                                    scale_multiplier = scale_multilier,
                                                    clearance = clearance,
                                                    base_thickness_mm = base_thickness_mm,
                                                    projection = ProjType.Stereographic)

        print(f"ecliptic body generated")

    
        # contours for remover, and adder bodies
        list_of_all_star_contours, list_of_all_line_contours = get_all_stars_and_lines( list_of_puzzle_pieces = list_of_puzzle_pieces,
                                                                                        scale_multiplier = scale_multilier,
                                                                                        projection=ProjType.Stereographic
                                                                                        )

        print(f"All stars an lines body generated")

  
        star_remover__body = get_remover__body_list(list_of_all_star_contours,
                                                    scale_multilier, 
                                                    clearance,
                                                    base_thickness_mm)
        
        line_remover__body = get_remover__body_list(list_of_all_line_contours,
                                                    scale_multilier, 
                                                    clearance,
                                                    base_thickness_mm)

        ultimate_remover__body = trimesh.boolean.union([line_remover__body,  star_remover__body, ecliptic_remover__body], engine="manifold")
        ultimate_remover__body.export(f"ultimate_remover.stl")
        print(f"remover body generated")

            
        star_adder__body = get_adder__body(list_of_all_star_contours, 
                                           extrude_height = 3*base_thickness_mm/3 + (3-1)*0.1,
                                           clearance = clearance)
        
        line_adder__body = get_adder__body(list_of_all_line_contours, 
                                           extrude_height = 2*base_thickness_mm/3 + (2-1)*0.1,
                                           clearance = clearance)

        print(f"Adder body generated")

 
        def get_background():
            BACKGROUND_VERTICAL_SIZE = 2
            BACKGROUND_HORIZONTAL_SIZE = pi+0.5
            background = OnePieceOfPuzzle(border = ClosedDrawing([Vector(-BACKGROUND_VERTICAL_SIZE,BACKGROUND_HORIZONTAL_SIZE,0), 
                                                                Vector(BACKGROUND_VERTICAL_SIZE,BACKGROUND_HORIZONTAL_SIZE,0), 
                                                                Vector(BACKGROUND_VERTICAL_SIZE, -BACKGROUND_HORIZONTAL_SIZE, 0), 
                                                                Vector(-BACKGROUND_VERTICAL_SIZE, -BACKGROUND_HORIZONTAL_SIZE, 0)]),
                                        name="background")
            return background
        background = get_background()

        print(f"background generted")


        for piece in (background, *list_of_puzzle_pieces):

            print(f"Now generating:\t{piece.name}")


            layer_contour__polygon = get_layer_polygon(piece, scale_multilier, clearance)


            # this will be the cutout. 
            # everything needs to be generated first, then make the intersection.
            # this way the adjacent contellation lines will be visible on the actual piece.
            base_working_area = trimesh.creation.extrude_polygon(layer_contour__polygon, height = 10*base_thickness_mm)




            # BLACK

            black__body = get_body(layer_contour__polygon, 
                                   height           = base_thickness_mm/3, 
                                   union_list       = [], 
                                   translation_val  = 2*base_thickness_mm/3)

            black_subtracted_body       = trimesh.boolean.difference([black__body, ultimate_remover__body], engine="manifold") 
            
            black_intersected__body     = trimesh.boolean.intersection([black_subtracted_body, base_working_area],     engine="manifold")
            black_intersected__body.export(f"{piece.name}_black.stl")

            print("\t-black layer done")



            # WHITE

            white__body = get_body(layer_contour__polygon, 
                                   height           = base_thickness_mm/3, 
                                   union_list       = [line_adder__body], 
                                   translation_val  = 1*base_thickness_mm/3)

            white_subtracted__body      = trimesh.boolean.difference([white__body, star_remover__body],engine="manifold")
            
            white_intersected__body     = trimesh.boolean.intersection([white_subtracted__body, base_working_area],     engine="manifold")
            white_intersected__body.export(f"{piece.name}_white.stl")

            print("\t-white layer done")
            

            
            # TRANSPARENT

            trans__body = get_body(layer_contour__polygon, 
                                   height           = base_thickness_mm/3, 
                                   union_list       = [star_adder__body], 
                                   translation_val  = 0*base_thickness_mm/3)

            trans_subtracted__body      = trans__body

            trans_intersected__body     = trimesh.boolean.intersection([trans_subtracted__body, base_working_area],     engine="manifold")
            trans_intersected__body.export(f"{piece.name}_trans.stl")

            print("\t-trans layer done")