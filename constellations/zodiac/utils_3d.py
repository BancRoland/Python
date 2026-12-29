from utils import *


def get_adder__body(list_of_all_contours: list[ClosedDrawing],
                    extrude_height,
                    clearance):
    my_list = []

    for object in list_of_all_contours:
        # white_object.multiply_with_scalar(multiplier)
        poly = Polygon(object.i_want_to_make_polygon())
        poly = poly.buffer(-clearance)
        positive__body = trimesh.creation.extrude_polygon(poly, height = extrude_height)

        my_list.append(positive__body)

    positive__body = trimesh.boolean.union(my_list, engine="manifold")

    return positive__body


def get_remover__body_list(list_of_all_contours: list[ClosedDrawing],
                           scale_multilier: float,
                           clearance: float,
                           base_thickness_mm: float):
    remover__body_list=[]

    for contours in list_of_all_contours:

        contours.multiply_with_scalar(scale_multilier)

        countour__body = Polygon(contours.i_want_to_make_polygon())
        countour__body = countour__body.buffer(5*clearance)


        remover__body_element = trimesh.creation.extrude_polygon(countour__body, height = 10*base_thickness_mm)

        remover__body_list.append(remover__body_element)
    
    remover__body = trimesh.boolean.union(remover__body_list, engine="manifold")

    return remover__body





def get_ecliptic_lines(eclitic_dots: list[ClosedDrawing],
                       scale_multilier,
                       clearance,
                       base_thickness_mm):  



    ecliptical_line__remover_list = []  # 
    for e in eclitic_dots:

        for shiftval in [-2*np.pi,0,2*np.pi]:
            piece_copied = copy.deepcopy(e)
            piece_copied.multiply_with_scalar(scale_multilier)

            piece_shifted = piece_copied.shift_points(shifting_vector = Vector(x= 0, y= shiftval*scale_multilier, z=0))

            ecliptic_line__poly = Polygon(piece_shifted.i_want_to_make_polygon())
            ecliptic_line__poly = ecliptic_line__poly.buffer(5*clearance)

            ecliptic_line__body = trimesh.creation.extrude_polygon(ecliptic_line__poly, height = 0.6*base_thickness_mm/3)
            ecliptic_line__body.apply_translation([0, 0, 2.5*base_thickness_mm/3])
            ecliptical_line__remover_list.append(ecliptic_line__body)

    ecliptic_remover__body = trimesh.boolean.union(ecliptical_line__remover_list, engine="manifold")
    return ecliptic_remover__body


def get_all_stars_and_lines(list_of_puzzle_pieces: list[OnePieceOfPuzzle],
                            scale_multilier: float):
    """
    gives back the contours from stars and lines for a list of pieces
    """
    # EVERYTHING IS ALREADY DONE HERE

    list_of_all_star_contours: list[ClosedDrawing] = []
    list_of_all_line_contours: list[ClosedDrawing] = []

    # all stars should be repeated outside the borders for the cylindrical projecton
    # this is only an esthetical thing. onyl the stars, not the lines
    for piece in list_of_puzzle_pieces:

        # shift on left, one middle, one right
        for shiftval in [-2*np.pi,0,2*np.pi]:
            piece_copied    = copy.deepcopy(piece)
            piece_shifted   = piece_copied.shift_points(shifting_vector = Vector(x= 0, y= shiftval*scale_multilier, z=0))

            list_of_all_star_contours.extend(piece_shifted.star_contours)

            if shiftval == 0:
                list_of_all_line_contours.extend(piece_shifted.line_contours)
    
    return list_of_all_star_contours, list_of_all_line_contours
