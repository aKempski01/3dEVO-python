import numpy as np

from neighbourhood import NeighbourController
from problem.ProblemController import ProblemController
from reproduction.ReproductionController import ReproductionController
from utils.Enums import SpatialityStrategy
from utils.ParamHandler import ParamHandler

from scipy.optimize import minimize

class Optimizing(ReproductionController):
    def __init__(self, param_handler: ParamHandler, neighbour_controller: NeighbourController, problem_controller: ProblemController):
        super().__init__(param_handler, neighbour_controller, problem_controller)


    def reproduce(self, game_matrix: np.ndarray, pay_off_matrix: np.ndarray, indices: np.ndarray):
        if self.param_handler.num_dim == 2:
            return self.__reproduction_2d(game_matrix, pay_off_matrix, indices)
        elif self.param_handler.num_dim == 3:
            return self.__reproduction_3d(game_matrix, pay_off_matrix, indices)
        else:
            raise ValueError("Incorrect number of dimensions")

    def __min_fun_2d(self, w, _gm, idx):
        _gm[idx[0], idx[1]] = w
        return self.problem_controller.fitness_for_point(_gm, idx)


    def __optimize_2d(self, _gm, idx):
        _gm_temp = _gm.copy()

        if self.param_handler.spatiality_strategy == SpatialityStrategy.SPATIAL:
            vals = np.array(list(range(self.param_handler.num_phenotypes)))
            encoded_vals = np.zeros((vals.size, vals.max() + 1), dtype=int)
            encoded_vals[np.arange(vals.size), vals] = 1
            hist = []
            for v in encoded_vals:
                _gm_temp[idx[0], idx[1]] = v
                hist.append(self.problem_controller.fitness_for_point(_gm, idx))

            _gm_temp[idx[0], idx[1]] = encoded_vals[np.argmax(hist)]
            return _gm_temp

        elif self.param_handler.spatiality_strategy == SpatialityStrategy.MIXED:
            w_0 = _gm[idx[0], idx[1]]
            f = minimize(self.__min_fun_2d, w_0, args=(_gm, idx), method="Nelder-Mead",
                     constraints={'type': 'eq', 'fun': lambda x: 1 - np.sum(x)}, bounds = ([0]*self.param_handler.num_phenotypes, [1]*self.param_handler.num_phenotypes))

            _gm_temp[idx[0], idx[1]] = f.x

            return _gm_temp




    def __reproduction_2d(self, game_matrix: np.ndarray, pay_off_matrix: np.ndarray, indices: np.ndarray):
        if self.problem_controller == None:
            raise ValueError("Problem controller shall not be None for optimizing the function")

        _gm = game_matrix.copy()
        for idx in indices:
            _gm = self.__optimize_2d(_gm.copy(), idx)
        return _gm



    def __min_fun_3d(self, w, _gm, idx):
        _gm[idx[0], idx[1], idx[2]] = w
        return self.problem_controller.fitness_for_point(_gm, idx)


    def __optimize_3d(self, _gm, idx):
        _gm_temp = _gm.copy()
        if self.param_handler.spatiality_strategy == SpatialityStrategy.SPATIAL:
            vals = np.array(list(range(self.param_handler.num_phenotypes)))
            encoded_vals = np.zeros((vals.size, vals.max() + 1), dtype=int)
            encoded_vals[np.arange(vals.size), vals] = 1
            hist = []
            for v in encoded_vals:
                _gm_temp = _gm.copy()
                _gm_temp[idx[0], idx[1], idx[2]] = v
                hist.append(self.problem_controller.fitness_for_point(_gm, idx))

            _gm_temp[idx[0], idx[1], idx[2]] = encoded_vals[np.argmax(hist)]

            return _gm_temp

        elif self.param_handler.spatiality_strategy == SpatialityStrategy.MIXED:
            w_0 = _gm[idx[0], idx[1], idx[2]]
            f = minimize(self.__min_fun_2d, w_0, args=(_gm, idx), method="Nelder-Mead",
                     constraints={'type': 'eq', 'fun': lambda x: 1 - np.sum(x)}, bounds = ([0]*self.param_handler.num_phenotypes, [1]*self.param_handler.num_phenotypes))

            _gm_temp[idx[0], idx[1]] = f.x

            return _gm_temp


    def __reproduction_3d(self, game_matrix: np.ndarray, pay_off_matrix: np.ndarray, indices: np.ndarray):

        _gm = game_matrix.copy()
        for idx in indices:
            neighbours = self.neighbour_controller.get_cell_neighbours_3d(idx[0], idx[1], idx[2])
            fit_list = []
            for n in neighbours:
                fit_list.append(pay_off_matrix[n[0], n[1], n[2]])

            best_n = neighbours[np.argmax(fit_list)]

            _gm[idx[0], idx[1], idx[2]] = game_matrix[best_n[0], best_n[1], best_n[2]].copy()

        return _gm